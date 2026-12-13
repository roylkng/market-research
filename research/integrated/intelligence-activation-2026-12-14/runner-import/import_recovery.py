"""Reconstruct the reviewed CC001 recovery history using ordinary Git.

Read only the pinned Git-blob inventory. Publish only the separate recovery ref.
Never write main, cc001-state, or the helper branch. No source payload is executed.
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import hashlib
import json
import os
import re
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

REPOSITORY = "roylkng/market-research"
BASE = "e39eb657820693887257664f8573b32c8671a4d2"
FINAL_LOCAL = "dc5fc4fdab621c72b72bf31fb0001acce152c73c"
PLAN_SHA256 = "c9cfe617428d44a81684ae8ed4d8104b365521b90cf8a7a6563ae9175ed33ac1"
TARGET = "recovery/cc001-failed-runs-20261214"
HELPER = "recovery/source-import-20261214"
SHA = re.compile(r"[0-9a-f]{40}\Z")


def now():
    return datetime.now(UTC).isoformat()


def git(*args, data=None, env=None, check=True):
    result = subprocess.run(
        ["git", *args], input=data, capture_output=True,
        env=env, check=False,
    )
    if check and result.returncode:
        # Git command arguments here contain only repository paths, refs and SHAs.
        # Do not include arbitrary stderr or environment values in exceptions.
        raise RuntimeError(f"Git {args[0]} failed with status {result.returncode}")
    return result


def object_sha(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def read_plan(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PLAN_SHA256:
        raise ValueError("Recovery plan hash differs from the reviewed exact bytes")
    plan = json.loads(raw)
    if (plan["repository_full_name"], plan["base"], plan["head"]) != (
        REPOSITORY, BASE, FINAL_LOCAL,
    ):
        raise ValueError("Unexpected repository or recovery endpoints")
    if len(plan["commits"]) != 13 or len(plan["blobs"]) != 758:
        raise ValueError("Unexpected recovery inventory size")
    parent = BASE
    for commit in plan["commits"]:
        if commit["local_parent"] != parent:
            raise ValueError("Local recovery ancestry is not the reviewed linear chain")
        for field in ("local_commit", "local_parent", "base_tree", "tree_sha"):
            if not SHA.fullmatch(commit[field]):
                raise ValueError("Invalid object identity")
        if not isinstance(commit["message"], str) or len(commit["message"]) > 4096:
            raise ValueError("Unexpected commit message")
        seen = set()
        for entry in commit["entries"]:
            path_value = entry["path"]
            path_parts = PurePosixPath(path_value).parts
            if (
                not path_parts or path_value.startswith("/")
                or any(p in {".", "..", ".git"} for p in path_parts)
                or any(c in path_value for c in "\0\n\r\t")
                or path_value in seen
            ):
                raise ValueError("Unsafe or duplicated inventory path")
            if entry["type"] != "blob" or entry["mode"] != "100644":
                raise ValueError("Unexpected source object type or mode")
            if entry["sha"] not in plan["blobs"]:
                raise ValueError("Change references a blob outside the pinned inventory")
            seen.add(path_value)
        parent = commit["local_commit"]
    if parent != FINAL_LOCAL:
        raise ValueError("Unexpected local chain head")
    for sha, spec in plan["blobs"].items():
        if not SHA.fullmatch(sha) or type(spec["size"]) is not int or spec["size"] < 0:
            raise ValueError("Invalid blob inventory")
    if sum(b["size"] for b in plan["blobs"].values()) != 78293427:
        raise ValueError("Unexpected total recovery bytes")
    return plan


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RuntimeError("Unexpected Git blob API redirect")


def fetch_blob(sha, expected_size, allow_network, stopped):
    if stopped.is_set():
        raise RuntimeError("Blob read cancelled after another verification failure")
    existing = git("cat-file", "-t", sha, check=False)
    if existing.returncode == 0:
        if existing.stdout.strip() != b"blob":
            raise ValueError("Existing object is not a blob")
        raw = git("cat-file", "blob", sha).stdout
        origin = "EXISTING_LOCAL_GIT_OBJECT"
    else:
        if not allow_network:
            raise RuntimeError(f"Required blob absent locally: {sha}")
        token = os.environ.get("RECOVERY_GITHUB_TOKEN")
        if not token:
            raise RuntimeError("Repository workflow token is unavailable")
        request = urllib.request.Request(
            f"https://api.github.com/repos/{REPOSITORY}/git/blobs/{sha}",
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "reviewed-cc001-recovery-import",
            },
        )
        opener = urllib.request.build_opener(NoRedirect())
        for attempt in range(3):
            if stopped.is_set():
                raise RuntimeError("Blob read cancelled after another verification failure")
            try:
                with opener.open(request, timeout=45) as response:
                    body = json.load(response)
                break
            except urllib.error.HTTPError as exc:
                if exc.code not in {429, 500, 502, 503, 504} or attempt == 2:
                    raise RuntimeError(f"Blob {sha} API HTTP {exc.code}") from None
                time.sleep(2 * (attempt + 1))
            except (TimeoutError, urllib.error.URLError):
                if attempt == 2:
                    raise RuntimeError(f"Blob {sha} transport failed") from None
                time.sleep(2 * (attempt + 1))
        if body.get("sha") != sha or body.get("encoding") != "base64":
            raise ValueError("Git blob response identity or encoding mismatch")
        raw = base64.b64decode("".join(body["content"].split()), validate=True)
        if body.get("size") != len(raw):
            raise ValueError("Git blob response size mismatch")
        origin = "PINNED_REPOSITORY_GIT_BLOB_API"
    if len(raw) != expected_size or object_sha(raw) != sha:
        raise ValueError(f"Exact blob verification failed: {sha}")
    return {"sha": sha, "bytes": len(raw), "origin": origin}, raw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--allow-network", action="store_true")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    receipt = {
        "repository": REPOSITORY, "source_base": BASE,
        "target_branch": TARGET, "plan_sha256": PLAN_SHA256,
        "started_at_utc": now(), "status": "STARTED",
        "active_state_changed": False, "main_changed": False,
        "published": False, "verified_blobs": [], "commits": [],
        "publication_attempted": False, "push_returned_success": False,
        "ref_readback_verified": False,
        "publication_clock_is_original_source_clock": False,
    }
    args.receipt.parent.mkdir(parents=True, exist_ok=True)

    def save():
        args.receipt.write_text(json.dumps(receipt, indent=2) + "\n")

    save()
    try:
        plan = read_plan(args.plan)
        if args.publish:
            if (
                os.environ.get("GITHUB_REPOSITORY") != REPOSITORY
                or os.environ.get("GITHUB_REF") != f"refs/heads/{HELPER}"
                or os.environ.get("GITHUB_EVENT_NAME") != "push"
            ):
                raise ValueError("Publication requires the dedicated one-off workflow branch")
            target = git("ls-remote", "--exit-code", "--heads", "origin", f"refs/heads/{TARGET}", check=False)
            if target.returncode != 2:
                raise RuntimeError("Target recovery ref already exists or cannot be checked")
            git("fetch", "--depth=1", "--no-tags", "origin", BASE)
        if git("cat-file", "-t", BASE).stdout.strip() != b"commit":
            raise ValueError("Recovery base is unavailable")
        base_tree = git("rev-parse", f"{BASE}^{{tree}}").stdout.decode().strip()
        if base_tree != plan["commits"][0]["base_tree"]:
            raise ValueError("Recovery base tree mismatch")
        items = list(plan["blobs"].items())
        # Network reads are independent. Persist each verified blob sequentially.
        stopped = threading.Event()
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=4)
        futures = {
            pool.submit(fetch_blob, sha, spec["size"], args.allow_network, stopped): sha
            for sha, spec in items
        }
        try:
            for future in concurrent.futures.as_completed(futures):
                verified, raw = future.result()
                written = git("hash-object", "-w", "--stdin", data=raw).stdout.decode().strip()
                if written != verified["sha"]:
                    raise ValueError("Written Git blob differs from verified bytes")
                receipt["verified_blobs"].append(verified)
                if len(receipt["verified_blobs"]) % 50 == 0:
                    save()
                    print(f"Verified {len(receipt['verified_blobs'])}/758 exact blobs", flush=True)
        except Exception as exc:
            stopped.set()
            for pending in futures:
                pending.cancel()
            receipt["status"] = "BLOB_VERIFICATION_FAILED"
            receipt["failure"] = str(exc)
            receipt["failed_at_utc"] = now()
            save()
            pool.shutdown(wait=False, cancel_futures=True)
            raise
        else:
            pool.shutdown(wait=True)
        receipt["verified_blobs"].sort(key=lambda item: item["sha"])
        save()
        parent = BASE
        with tempfile.TemporaryDirectory(prefix="cc001-recovery-index-") as temp:
            env = dict(os.environ)
            env["GIT_INDEX_FILE"] = str(Path(temp) / "index")
            env["GIT_AUTHOR_NAME"] = "marketlab-research-bot"
            env["GIT_AUTHOR_EMAIL"] = "marketlab-research-bot@users.noreply.github.com"
            env["GIT_COMMITTER_NAME"] = env["GIT_AUTHOR_NAME"]
            env["GIT_COMMITTER_EMAIL"] = env["GIT_AUTHOR_EMAIL"]
            for position, item in enumerate(plan["commits"], 1):
                actual_base_tree = git("rev-parse", f"{parent}^{{tree}}").stdout.decode().strip()
                if actual_base_tree != item["base_tree"]:
                    raise ValueError(f"Parent tree mismatch in snapshot {position}")
                git("read-tree", parent, env=env)
                updates = b"".join(
                    f"{entry['mode']} {entry['sha']}\t{entry['path']}\0".encode()
                    for entry in item["entries"]
                )
                git("update-index", "-z", "--index-info", data=updates, env=env)
                tree = git("write-tree", env=env).stdout.decode().strip()
                if tree != item["tree_sha"]:
                    raise ValueError(f"Exact tree mismatch in snapshot {position}")
                clock = now()
                env["GIT_AUTHOR_DATE"] = clock
                env["GIT_COMMITTER_DATE"] = clock
                commit = git(
                    "commit-tree", tree, "-p", parent,
                    data=item["message"].encode(), env=env,
                ).stdout.decode().strip()
                receipt["commits"].append({
                    "sequence": position, "local_commit": item["local_commit"],
                    "remote_commit": commit, "parent": parent, "tree_sha": tree,
                    "created_at_utc": clock,
                })
                parent = commit
                save()
                print(f"Verified exact snapshot tree {position}/13: {tree}", flush=True)
        chain = git("rev-list", "--reverse", f"{BASE}..{parent}").stdout.decode().splitlines()
        if chain != [c["remote_commit"] for c in receipt["commits"]]:
            raise ValueError("Final ancestry differs from the thirteen reviewed snapshots")
        git("fsck", "--connectivity-only", "--no-dangling", parent)
        receipt["recovery_head"] = parent
        receipt["verified_bytes"] = sum(b["bytes"] for b in receipt["verified_blobs"])
        receipt["status"] = "VERIFIED_NOT_PUBLISHED"
        save()
        if args.publish:
            target = git("ls-remote", "--exit-code", "--heads", "origin", f"refs/heads/{TARGET}", check=False)
            if target.returncode != 2:
                raise RuntimeError("Target ref appeared before publication, refusing overwrite")
            # No force. Only the dedicated recovery ref is eligible for this push.
            receipt["publication_attempted"] = True
            receipt["publication_attempted_at_utc"] = now()
            save()
            git("push", "origin", f"{parent}:refs/heads/{TARGET}")
            receipt["push_returned_success"] = True
            receipt["push_returned_at_utc"] = now()
            save()
            readback = git("ls-remote", "--exit-code", "--heads", "origin", f"refs/heads/{TARGET}").stdout.decode().split()
            if readback != [parent, f"refs/heads/{TARGET}"]:
                raise RuntimeError("Published recovery ref readback mismatch")
            receipt["published"] = True
            receipt["ref_readback_verified"] = True
            receipt["status"] = "RECOVERY_BRANCH_PUBLISHED_ACTIVE_STATE_UNCHANGED"
        receipt["completed_at_utc"] = now()
        save()
        print(json.dumps({k: v for k, v in receipt.items() if k not in {"verified_blobs", "commits"}}))
    except Exception as exc:
        receipt["status"] = "FAILED"
        receipt["failure"] = str(exc)
        receipt["failed_at_utc"] = now()
        save()
        raise


if __name__ == "__main__":
    main()
