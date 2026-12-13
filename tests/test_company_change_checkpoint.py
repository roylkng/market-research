from __future__ import annotations

import zipfile

import pytest

from marketlab.company_change import ChangeError
from marketlab.company_change_checkpoint import checkpoint, restore
from marketlab.company_change_store import EvidenceStore


def test_checkpoint_restores_actual_bytes_and_database(tmp_path):
    with EvidenceStore(tmp_path / 'old') as store:
        cap = store.capture(b'original response', {'url': 'https://example.test/source'})
        blob = cap['raw_sha256']
    archive = tmp_path / 'state.zip'
    info = checkpoint(tmp_path / 'old', archive)
    assert info['file_count'] == 2
    restore(archive, tmp_path / 'new')
    with EvidenceStore(tmp_path / 'new') as store:
        assert store.get_capture(cap['id'])['raw_sha256'] == blob
        assert store.read_blob(blob) == b'original response'


def test_restore_never_overwrites_existing_workspace(tmp_path):
    root = tmp_path / 'existing'
    root.mkdir()
    (root / 'precious').write_text('keep')
    with pytest.raises(ChangeError, match='empty'):
        restore(tmp_path / 'none.zip', root)
    assert (root / 'precious').read_text() == 'keep'


@pytest.mark.parametrize('name', ['../outside', '/absolute', 'blobs/../../bad', 'code.py'])
def test_archive_path_escape_and_unknown_files_rejected(tmp_path, name):
    archive = tmp_path / 'bad.zip'
    with zipfile.ZipFile(archive, 'w') as z:
        z.writestr(name, b'x')
    with pytest.raises(ChangeError):
        restore(archive, tmp_path / 'dest')


def test_workspace_symlinks_not_checkpointed(tmp_path):
    root = tmp_path / 'w'
    with EvidenceStore(root):
        pass
    (root / 'blobs').mkdir()
    (root / 'blobs' / 'link').symlink_to('/etc/passwd')
    with pytest.raises(ChangeError, match='symlink'):
        checkpoint(root, tmp_path / 'bad.zip')


def _rows(root, table):
    import sqlite3

    with sqlite3.connect(root / 'evidence.sqlite3') as database:
        return database.execute(f'SELECT * FROM {table} ORDER BY id').fetchall()


def test_split_checkpoint_migrates_above_legacy_cap_and_preserves_ledger(tmp_path, monkeypatch):
    import marketlab.company_change_checkpoint as module

    old, objects, archive = tmp_path / 'old', tmp_path / 'source-objects', tmp_path / 'state.zip'
    with EvidenceStore(old) as store:
        capture = store.capture(b'A' * 600_000, {'url': 'https://example.test/one'})
        store.capture(b'B' * 600_000, {'url': 'https://example.test/two'})
        store.db.execute('INSERT INTO extractions VALUES (?,?,?,?,?,?)',
                         ('extraction', capture['id'], 'recipe', '2026-12-12T00:00:00Z', 'event', '{}'))
        store.db.execute('INSERT INTO reviews VALUES (?,?,?,?,?,?)',
                         ('review', 'extraction', '2026-12-12T00:00:01Z', 'reviewer', 'HOLD', 'Unresolved'))
        store.db.commit()
    monkeypatch.setattr(module, 'MAX_EXPANDED', 1024 * 1024)
    with pytest.raises(ChangeError, match='storage limit'):
        checkpoint(old, archive)
    before = {table: _rows(old, table) for table in ('captures', 'extractions', 'reviews')}
    receipt = checkpoint(old, archive, objects)
    assert receipt['format'] == module.SPLIT_MARKER
    assert receipt['expanded_bytes'] > module.MAX_EXPANDED
    assert receipt['active_expanded_bytes'] < module.MAX_EXPANDED
    assert receipt['storage_compressed_bytes'] < module.MAX_COMPRESSED
    assert receipt['source_object_count'] == 2
    with zipfile.ZipFile(archive) as packed:
        assert all(not name.startswith('blobs/') for name in packed.namelist())
    restore(archive, tmp_path / 'restored', objects)
    assert {table: _rows(tmp_path / 'restored', table) for table in before} == before
    for blob in old.glob('blobs/*/*'):
        assert (tmp_path / 'restored' / blob.relative_to(old)).read_bytes() == blob.read_bytes()
    assert len(list(old.glob('blobs/*/*'))) == 2  # Migration never deletes originals.


def test_split_checkpoint_reuses_immutable_objects_and_roundtrips_new_source(tmp_path):
    import hashlib

    root, objects, archive = tmp_path / 'old', tmp_path / 'source-objects', tmp_path / 'state.zip'
    with EvidenceStore(root) as store:
        store.capture(b'first source', {'url': 'https://example.test/first'})
    checkpoint(root, archive, objects)
    old_objects = {p: (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest())
                   for p in objects.glob('*/*.gz')}
    with EvidenceStore(root) as store:
        new = store.capture(b'new original' * 100_000, {'url': 'https://example.test/new'})
    receipt = checkpoint(root, archive, objects)
    assert receipt['source_object_count'] == 2
    assert {p: (p.stat().st_mtime_ns, hashlib.sha256(p.read_bytes()).hexdigest()) for p in old_objects} == old_objects
    restore(archive, tmp_path / 'restored')  # Standard sibling location is auto-detected.
    with EvidenceStore(tmp_path / 'restored') as store:
        assert store.read_blob(new['raw_sha256']) == b'new original' * 100_000


@pytest.mark.parametrize('damage', ['corrupt', 'missing'])
def test_split_restore_checks_every_object_before_promoting_any_file(tmp_path, damage):
    root, objects, archive = tmp_path / 'old', tmp_path / 'objects', tmp_path / 'state.zip'
    with EvidenceStore(root) as store:
        store.capture(b'original', {'url': 'https://example.test/source'})
    checkpoint(root, archive, objects)
    blob = next(objects.glob('*/*.gz'))
    if damage == 'corrupt':
        blob.write_bytes(b'corrupt')
    else:
        blob.unlink()
    target = tmp_path / 'restored'
    with pytest.raises(ChangeError, match='object'):
        restore(archive, target, objects)
    assert list(target.iterdir()) == []


def test_failed_split_save_preserves_previous_checkpoint(tmp_path, monkeypatch):
    import marketlab.company_change_checkpoint as module

    root, objects, archive = tmp_path / 'old', tmp_path / 'objects', tmp_path / 'state.zip'
    with EvidenceStore(root) as store:
        store.capture(b'original', {'url': 'https://example.test/source'})
    receipt = checkpoint(root, archive, objects)
    previous = archive.read_bytes()
    monkeypatch.setattr(module, 'MAX_COMPRESSED', receipt['storage_compressed_bytes'] - 1)
    with pytest.raises(ChangeError, match='compressed'):
        checkpoint(root, archive, objects)
    assert archive.read_bytes() == previous
    monkeypatch.setattr(module, 'MAX_COMPRESSED', 80 * 1024 * 1024)
    next(objects.glob('*/*.gz')).write_bytes(b'corrupt')
    with pytest.raises(ChangeError, match='integrity'):
        checkpoint(root, archive, objects)
    assert archive.read_bytes() == previous


def test_actual_free_disk_is_checked_before_split_save_or_restore(tmp_path, monkeypatch):
    from types import SimpleNamespace

    import marketlab.company_change_checkpoint as module

    root, objects, archive = tmp_path / 'old', tmp_path / 'objects', tmp_path / 'state.zip'
    with EvidenceStore(root) as store:
        store.capture(b'original', {'url': 'https://example.test/source'})
    checkpoint(root, archive, objects)
    previous = archive.read_bytes()
    monkeypatch.setattr(module.shutil, 'disk_usage', lambda path: SimpleNamespace(free=0))
    with pytest.raises(ChangeError, match='free-disk'):
        checkpoint(root, archive, objects)
    assert archive.read_bytes() == previous
    with pytest.raises(ChangeError, match='free-disk'):
        restore(archive, tmp_path / 'restored', objects)
    assert list((tmp_path / 'restored').iterdir()) == []


def test_unpersisted_originals_cannot_bypass_compressed_admission_budget(tmp_path, monkeypatch):
    import marketlab.company_change_checkpoint as module

    root, objects = tmp_path / 'old', tmp_path / 'objects'
    with EvidenceStore(root) as store:
        store.capture(b'large source' * 100_000, {'url': 'https://example.test/source'})
    monkeypatch.setattr(module, 'MAX_COMPRESSED', 1024 * 1024)
    pending = module.storage_headroom(root, objects, additional_source_bytes=4, reserve_bytes=8)
    assert pending['reason'] == 'DURABLE_STORAGE_HEADROOM_REQUIRED'
    # A verified immutable object earns compressed credit, an empty folder does not.
    monkeypatch.setattr(module, 'MAX_COMPRESSED', 80 * 1024 * 1024)
    checkpoint(root, tmp_path / 'state.zip', objects)
    monkeypatch.setattr(module, 'MAX_COMPRESSED', 1024 * 1024)
    saved = module.storage_headroom(root, objects, additional_source_bytes=4, reserve_bytes=8)
    assert saved['allowed'] is True
    assert saved['pending_source_bytes'] == 0


def test_split_source_size_and_canonical_hash_path_are_enforced(tmp_path, monkeypatch):
    import marketlab.company_change_checkpoint as module

    root = tmp_path / 'old'
    with EvidenceStore(root) as store:
        cap = store.capture(b'original', {'url': 'https://example.test/source'})
    monkeypatch.setattr(module, 'MAX_SOURCE_BYTES', 3)
    with pytest.raises(ChangeError, match='size or integrity'):
        checkpoint(root, tmp_path / 'state.zip', tmp_path / 'objects')
    monkeypatch.setattr(module, 'MAX_SOURCE_BYTES', 16 * 1024 * 1024)
    blob = root / 'blobs' / cap['raw_sha256'][:2] / cap['raw_sha256']
    blob.write_bytes(b'changed')
    with pytest.raises(ChangeError, match='integrity'):
        checkpoint(root, tmp_path / 'state.zip', tmp_path / 'objects')


def test_every_state_consumer_fetches_v2_objects_from_same_pinned_commit():
    from pathlib import Path

    import yaml

    workflows = Path(__file__).resolve().parents[1] / '.github/workflows'
    consumers = 0
    for path in workflows.glob('*.yml'):
        text = path.read_text()
        if 'company_change_checkpoint restore' not in text:
            continue
        consumers += 1
        for line in text.splitlines():
            if 'company_change_checkpoint restore' in line:
                assert '--objects ' in line, path.name
        if 'FETCH_HEAD:workspace.zip' in text:
            assert 'git archive FETCH_HEAD source-objects' in text, path.name
            assert 'git cat-file -e FETCH_HEAD:source-objects' in text, path.name
        else:
            assert 'git worktree add --detach "$CC_STATE" FETCH_HEAD' in text
    assert consumers == 8
    daily = yaml.safe_load((workflows / 'cc001-daily-operations.yml').read_text())
    trigger = daily.get('on', daily.get(True))
    assert trigger['schedule'] == [{'cron': '47 14 * * *'}]
    steps = daily['jobs']['refresh-research-workspace']['steps']
    export = next(step['run'] for step in steps if step.get('id') == 'export_state')
    assert 'add source-objects' in export
    assert export.index('company_change_checkpoint save') < export.index('build_intelligence_status.py')
    assert export.index('push origin HEAD:refs/heads/cc001-state') < export.index('test "$intelligence_status_ok"')
    assert '--force' not in export


def test_split_manifest_cannot_drop_all_originals_while_captures_remain(tmp_path):
    import json

    root, objects, archive = tmp_path / 'old', tmp_path / 'objects', tmp_path / 'state.zip'
    with EvidenceStore(root) as store:
        store.capture(b'original', {'url': 'https://example.test/source'})
    checkpoint(root, archive, objects)
    with zipfile.ZipFile(archive) as packed:
        members = {name: packed.read(name) for name in packed.namelist()}
    manifest = json.loads(members['manifest.json'])
    manifest.update(source_objects={}, source_expanded_bytes=0,
                    expanded_bytes=manifest['active_expanded_bytes'])
    members['manifest.json'] = json.dumps(manifest).encode()
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as packed:
        for name, raw in members.items():
            packed.writestr(name, raw)
    target = tmp_path / 'restored'
    with pytest.raises(ChangeError, match='missing original'):
        restore(archive, target, objects)
    assert list(target.iterdir()) == []
