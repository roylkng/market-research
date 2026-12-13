"""Bounded CC001 state: legacy ZIPs or metadata plus immutable original-source objects.

The v2 layout uses the existing state branch. It does not remove originals, accept
facts, or increase the 80-MiB compressed persistence budget. The 128-MiB bound
applies to active metadata, while original objects retain the transport's 16-MiB
per-source bound and are rehydrated only after integrity and free-disk checks.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import sqlite3
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from marketlab.company_change import ChangeError
from marketlab.company_change_store import loads_unique, writable_workspace

MAX_EXPANDED = 128 * 1024 * 1024
MAX_FILES = 25000
MAX_COMPRESSED = 80 * 1024 * 1024
# Same bound as company_change_pipeline.MAX_BYTES, without importing HTTP code.
MAX_SOURCE_BYTES = 16 * 1024 * 1024
MANIFEST_LIMIT = 5_000_000
DISK_RESERVE_BYTES = 128 * 1024 * 1024
MARKER = 'CC001-PILOT-STATE-v1'
SPLIT_MARKER = 'CC001-PILOT-STATE-v2'
CHUNK = 1024 * 1024
SHA = re.compile(r'[0-9a-f]{64}')


def _digest(path: Path) -> str:
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _disk_check(path: Path, required: int) -> None:
    while not path.exists():
        path = path.parent
    if shutil.disk_usage(path).free < required + DISK_RESERVE_BYTES:
        raise ChangeError('checkpoint free-disk headroom required')


def _files(root: Path, folders: tuple[str, ...]) -> list[tuple[str, Path]]:
    result = []
    for folder in folders:
        base = root / folder
        if base.is_symlink():
            raise ChangeError('workspace symlinks cannot be archived')
        for path in sorted(base.rglob('*')):
            if path.is_symlink():
                raise ChangeError('workspace symlinks cannot be archived')
            if path.is_file():
                result.append((path.relative_to(root).as_posix(), path))
            elif not path.is_dir():
                raise ChangeError('workspace contains a nonregular file')
    return result


def _originals(root: Path) -> dict[str, Path]:
    originals = {}
    for name, path in _files(root, ('blobs',)):
        digest = path.name
        if not SHA.fullmatch(digest) or name != f'blobs/{digest[:2]}/{digest}':
            raise ChangeError('noncanonical original-source path')
        if path.stat().st_size > MAX_SOURCE_BYTES or _digest(path) != digest:
            raise ChangeError('original-source size or integrity failure')
        originals[digest] = path
    return originals


def _object_path(objects: Path, digest: str) -> Path:
    return objects / digest[:2] / f'{digest}.gz'


def _verify_object(path: Path, digest: str, expected: dict | None = None,
                   output: Path | None = None) -> dict:
    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
        raise ChangeError('missing or unsafe source object')
    size = path.stat().st_size
    if size > MAX_COMPRESSED:
        raise ChangeError('source object compressed-size limit exceeded')
    compressed_hash = _digest(path)
    if expected and (size != expected['compressed_bytes'] or
                     compressed_hash != expected['compressed_sha256']):
        raise ChangeError('source object compressed integrity failure')
    total, raw_hash = 0, hashlib.sha256()
    if output:
        output.parent.mkdir(parents=True, exist_ok=True)
    target = output.open('xb') if output else None
    try:
        with gzip.open(path, 'rb') as stream:
            while chunk := stream.read(min(CHUNK, MAX_SOURCE_BYTES + 1 - total)):
                total += len(chunk)
                if total > MAX_SOURCE_BYTES:
                    raise ChangeError('source object expanded-size limit exceeded')
                raw_hash.update(chunk)
                if target:
                    target.write(chunk)
    except (OSError, EOFError) as exc:
        raise ChangeError('source object gzip integrity failure') from exc
    finally:
        if target:
            target.close()
    if raw_hash.hexdigest() != digest or (expected and total != expected['expanded_bytes']):
        raise ChangeError('source object original-byte integrity failure')
    return {'expanded_bytes': total, 'compressed_bytes': size,
            'compressed_sha256': compressed_hash}


def _inventory(objects: Path) -> dict[str, dict]:
    if objects.is_symlink():
        raise ChangeError('source object directory symlink forbidden')
    paths = _files(objects, ('.',))
    if len(paths) > MAX_FILES or sum(p.stat().st_size for _, p in paths) > MAX_COMPRESSED:
        raise ChangeError('source object store compressed-size or file-count limit exceeded')
    inventory = {}
    for name, path in paths:
        digest = path.stem
        if not SHA.fullmatch(digest) or name != f'{digest[:2]}/{digest}.gz':
            raise ChangeError('noncanonical source object path')
        inventory[digest] = _verify_object(path, digest)
    return inventory


def _publish_object(source: Path, objects: Path, digest: str) -> dict:
    target = _object_path(objects, digest)
    target.parent.mkdir(parents=True, exist_ok=True)
    _disk_check(objects, source.stat().st_size)
    # Same filesystem as the object store, so link publication is atomic and
    # refuses to replace an existing immutable object, even after interruption.
    with tempfile.TemporaryDirectory(prefix='.cc001-object-', dir=objects.parent) as temp:
        pending = Path(temp) / 'source.gz'
        with (source.open('rb') as raw, pending.open('wb') as packed,
              gzip.GzipFile(filename='', mode='wb', fileobj=packed, mtime=0) as output):
            shutil.copyfileobj(raw, output, CHUNK)
        info = _verify_object(pending, digest)
        try:
            os.link(pending, target)
        except FileExistsError:
            info = _verify_object(target, digest)
    return info


def storage_headroom(workspace: Path, objects: Path, *, additional_source_bytes: int,
                     reserve_bytes: int) -> dict:
    """Conservative pre-network admission. Final save checks exact compressed bytes.

    Unpersisted originals count at raw size. Existing objects receive compressed
    credit only after verification. Metadata also counts at raw size, so this is
    intentionally stricter than the final compressed checkpoint limit.
    """
    inventory = _inventory(objects)
    originals = _originals(workspace)
    metadata = [workspace / 'evidence.sqlite3', workspace / 'evidence.sqlite3-wal']
    metadata += [p for _, p in _files(workspace, ('reports',))]
    active = sum(p.stat().st_size for p in metadata if p.exists())
    pending_objects = [p for digest, p in originals.items() if digest not in inventory]
    pending = sum(p.stat().st_size for p in pending_objects)
    compressed = sum(item['compressed_bytes'] for item in inventory.values())
    estimate = compressed + pending + active + additional_source_bytes + reserve_bytes
    reason = None
    if active + reserve_bytes > MAX_EXPANDED:
        reason = 'ACTIVE_METADATA_HEADROOM_REQUIRED'
    elif (estimate > MAX_COMPRESSED or len(originals) + len(metadata) + 1 > MAX_FILES or
          len(inventory) + len(pending_objects) + 1 > MAX_FILES):
        reason = 'DURABLE_STORAGE_HEADROOM_REQUIRED'
    else:
        try:
            _disk_check(workspace, additional_source_bytes + reserve_bytes)
            _disk_check(objects, active + additional_source_bytes + reserve_bytes)
        except ChangeError:
            reason = 'FREE_DISK_HEADROOM_REQUIRED'
    return {'format': SPLIT_MARKER, 'allowed': reason is None, 'reason': reason,
            'active_expanded_bytes': active, 'source_compressed_bytes': compressed,
            'pending_source_bytes': pending, 'admission_compressed_bytes': estimate,
            'active_limit_bytes': MAX_EXPANDED, 'compressed_limit_bytes': MAX_COMPRESSED}


def _write_archive(output: Path, files: list[tuple[str, Path]], manifest: dict) -> None:
    encoded = json.dumps(manifest, sort_keys=True).encode()
    if len(encoded) > MANIFEST_LIMIT:
        raise ChangeError('checkpoint manifest size limit exceeded')
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, path in files:
            member = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            member.compress_type = zipfile.ZIP_DEFLATED
            digest = hashlib.sha256()
            with path.open('rb') as source, archive.open(member, 'w') as target:
                while chunk := source.read(CHUNK):
                    digest.update(chunk)
                    target.write(chunk)
            if digest.hexdigest() != manifest['files'][name]:
                raise ChangeError('metadata changed while checkpointing')
        member = zipfile.ZipInfo('manifest.json', date_time=(2026, 1, 1, 0, 0, 0))
        archive.writestr(member, encoded, compress_type=zipfile.ZIP_DEFLATED)


def checkpoint(workspace: Path, destination: Path, objects: Path | None = None) -> dict:
    root = writable_workspace(workspace)
    database = root / 'evidence.sqlite3'
    if database.is_symlink() or not database.is_file():
        raise ChangeError('no safe workspace database to checkpoint')
    if destination.is_symlink():
        raise ChangeError('checkpoint destination symlink forbidden')
    destination.parent.mkdir(parents=True, exist_ok=True)
    _disk_check(destination.parent, database.stat().st_size + MAX_COMPRESSED)
    inventory = _inventory(objects) if objects is not None else {}
    originals = _originals(root) if objects is not None else {}
    if objects is not None:
        objects = writable_workspace(objects)
    with tempfile.TemporaryDirectory(prefix='.cc001-checkpoint-', dir=destination.parent) as temp:
        staged = Path(temp)
        source = sqlite3.connect(database)
        target = sqlite3.connect(staged / 'evidence.sqlite3')
        try:
            source.backup(target)
            if target.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise ChangeError('database checkpoint integrity failure')
            if objects is not None and any(row[0] not in originals for row in target.execute(
                    'SELECT DISTINCT raw_sha256 FROM captures')):
                raise ChangeError('database references a missing original source')
        finally:
            target.close()
            source.close()
        folders = ('reports',) if objects is not None else ('blobs', 'reports')
        files = [('evidence.sqlite3', staged / 'evidence.sqlite3')] + _files(root, folders)
        active = sum(p.stat().st_size for _, p in files)
        if len(files) + len(originals) > MAX_FILES or active > MAX_EXPANDED:
            raise ChangeError('pilot active metadata storage limit reached' if objects is not None else
                              'pilot state storage limit reached, migrate to approved durable object storage')
        manifest = {'format': SPLIT_MARKER if objects is not None else MARKER,
                    'expanded_bytes': active,
                    'files': {name: _digest(p) for name, p in files}}
        if objects is not None:
            refs = {}
            stored = sum(item['compressed_bytes'] for item in inventory.values())
            for digest, path in originals.items():
                if digest not in inventory:
                    # A conservative preflight prevents newly published objects
                    # from exhausting the unchanged total compressed budget.
                    if stored + path.stat().st_size > MAX_COMPRESSED or len(inventory) >= MAX_FILES:
                        raise ChangeError('pilot compressed state limit reached')
                    inventory[digest] = _publish_object(path, objects, digest)
                    stored += inventory[digest]['compressed_bytes']
                refs[digest] = inventory[digest]
            source_bytes = sum(item['expanded_bytes'] for item in refs.values())
            manifest.update(active_expanded_bytes=active, source_expanded_bytes=source_bytes,
                            expanded_bytes=active + source_bytes, source_objects=refs)
        output = staged / 'checkpoint.zip'
        _write_archive(output, files, manifest)
        packed = output.stat().st_size
        stored = sum(item['compressed_bytes'] for item in inventory.values())
        if packed + stored > MAX_COMPRESSED:
            raise ChangeError('pilot compressed state limit reached')
        receipt = {'format': manifest['format'], 'file_count': len(files) + len(originals),
                   'expanded_bytes': manifest['expanded_bytes'], 'sha256': _digest(output)}
        if objects is not None:
            receipt.update(active_expanded_bytes=active, source_expanded_bytes=source_bytes,
                           source_object_count=len(originals), source_compressed_bytes=stored,
                           metadata_compressed_bytes=packed, storage_compressed_bytes=packed + stored,
                           active_limit_bytes=MAX_EXPANDED, compressed_limit_bytes=MAX_COMPRESSED,
                           source_object_max_bytes=MAX_SOURCE_BYTES)
        # Old checkpoint remains intact if any original, object, or bound fails.
        os.replace(output, destination)
    return receipt


def _archive_manifest(archive: zipfile.ZipFile) -> dict:
    members = archive.infolist()
    names = [m.filename for m in members]
    if len(names) > MAX_FILES + 1 or len(names) != len(set(names)):
        raise ChangeError('duplicate or excessive checkpoint members')
    if sum(m.file_size for m in members) > MAX_EXPANDED + MANIFEST_LIMIT:
        raise ChangeError('checkpoint expanded-size limit exceeded')
    for member in members:
        path = PurePosixPath(member.filename)
        if (path.is_absolute() or '..' in path.parts or '\\' in member.filename or
                path.as_posix() != member.filename or member.is_dir()):
            raise ChangeError('unsafe checkpoint path')
        if member.filename not in {'evidence.sqlite3', 'manifest.json'} and path.parts[0] not in {'blobs', 'reports'}:
            raise ChangeError('unexpected checkpoint member')
        if (member.external_attr >> 16) & 0o170000 == 0o120000:
            raise ChangeError('checkpoint symlinks forbidden')
    if 'manifest.json' not in names or archive.getinfo('manifest.json').file_size > MANIFEST_LIMIT:
        raise ChangeError('checkpoint manifest missing or too large')
    manifest = loads_unique(archive.read('manifest.json'))
    if (not isinstance(manifest, dict) or manifest.get('format') not in {MARKER, SPLIT_MARKER} or
            not isinstance(manifest.get('files'), dict) or
            set(manifest['files']) != set(names) - {'manifest.json'} or
            'evidence.sqlite3' not in manifest['files']):
        raise ChangeError('checkpoint manifest mismatch')
    if any(not isinstance(d, str) or not SHA.fullmatch(d) for d in manifest['files'].values()):
        raise ChangeError('invalid checkpoint digest')
    actual = sum(archive.getinfo(name).file_size for name in manifest['files'])
    if actual > MAX_EXPANDED:
        raise ChangeError('checkpoint active-size limit exceeded')
    if manifest['format'] == MARKER:
        if manifest.get('expanded_bytes') != actual:
            raise ChangeError('checkpoint expanded-size mismatch')
        return manifest
    refs = manifest.get('source_objects')
    if (not isinstance(refs, dict) or len(refs) + len(manifest['files']) > MAX_FILES or
            any(name.startswith('blobs/') for name in manifest['files'])):
        raise ChangeError('invalid split checkpoint source manifest')
    for digest, info in refs.items():
        if (not SHA.fullmatch(digest) or not isinstance(info, dict) or
                any(type(info.get(k)) is not int or info[k] < 0 for k in ('expanded_bytes', 'compressed_bytes')) or
                info['expanded_bytes'] > MAX_SOURCE_BYTES or
                not isinstance(info.get('compressed_sha256'), str) or not SHA.fullmatch(info['compressed_sha256'])):
            raise ChangeError('invalid source object manifest')
    source_bytes = sum(info['expanded_bytes'] for info in refs.values())
    if (manifest.get('active_expanded_bytes') != actual or manifest.get('source_expanded_bytes') != source_bytes or
            manifest.get('expanded_bytes') != actual + source_bytes):
        raise ChangeError('split checkpoint expanded-size mismatch')
    return manifest


def restore(archive_path: Path, workspace: Path, objects: Path | None = None) -> dict:
    root = writable_workspace(workspace)
    if any(root.iterdir()):
        raise ChangeError('restore requires an empty destination workspace')
    if archive_path.stat().st_size > MAX_COMPRESSED:
        raise ChangeError('checkpoint compressed-size limit exceeded')
    try:
        with zipfile.ZipFile(archive_path) as archive:
            manifest = _archive_manifest(archive)
            refs = manifest.get('source_objects', {}) if manifest['format'] == SPLIT_MARKER else {}
            if objects is None:
                objects = archive_path.parent / 'source-objects'
            if objects.is_symlink():
                raise ChangeError('source object directory symlink forbidden')
            if sum(info['compressed_bytes'] for info in refs.values()) + archive_path.stat().st_size > MAX_COMPRESSED:
                raise ChangeError('checkpoint compressed-size limit exceeded')
            _disk_check(root.parent, manifest['expanded_bytes'])
            with tempfile.TemporaryDirectory(prefix='.cc001-restore-', dir=root.parent) as temp:
                staged = Path(temp) / 'workspace'
                staged.mkdir()
                # No destination member is exposed until every metadata member
                # and original object has passed verification in the staging dir.
                for name, digest in manifest['files'].items():
                    path = staged / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with archive.open(name) as source, path.open('xb') as target:
                        shutil.copyfileobj(source, target, CHUNK)
                    if _digest(path) != digest:
                        raise ChangeError('checkpoint content integrity failure')
                for digest, info in refs.items():
                    _verify_object(_object_path(objects, digest), digest, info,
                                   staged / 'blobs' / digest[:2] / digest)
                with sqlite3.connect(staged / 'evidence.sqlite3') as database:
                    if database.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                        raise ChangeError('database restore integrity failure')
                    if manifest['format'] == SPLIT_MARKER and any(row[0] not in refs for row in database.execute(
                            'SELECT DISTINCT raw_sha256 FROM captures')):
                        raise ChangeError('database references a missing original source')
                os.replace(staged, root)
    except (zipfile.BadZipFile, sqlite3.DatabaseError, OSError, ValueError, KeyError, TypeError) as exc:
        raise ChangeError(f'checkpoint restore failed: {exc}') from exc
    return {'restored_files': len(manifest['files']) + len(refs), 'format': manifest['format']}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('save', 'restore'))
    parser.add_argument('--workspace', type=Path, required=True)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--objects', type=Path, help='v2 immutable source-object directory')
    args = parser.parse_args(argv)
    result = (checkpoint(args.workspace, args.archive, args.objects) if args.mode == 'save' else
              restore(args.archive, args.workspace, args.objects))
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
