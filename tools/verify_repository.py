#!/usr/bin/env python3
"""Verify known HB-V1 originals at a Git commit. No network or writes."""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

MANIFEST = 'IMPORT_EXPECTED_BLOBS_REV24.txt'
PIN = '8da8284a9633260dab1c62c78d7a5e7924937b5f85eeb14249c2029c93c97c7a'


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', default='.')
    parser.add_argument('--ref', default='HEAD')
    args = parser.parse_args()
    commit = git(args.repo, 'rev-parse', '--verify', args.ref + '^{commit}').decode().strip()
    raw = git(args.repo, 'show', commit + ':' + MANIFEST)
    if hashlib.sha256(raw).hexdigest() != PIN:
        raise ValueError('manifest hash mismatch')
    rows = [line.split(' ', 1) for line in raw.decode('utf-8').splitlines()]
    if len(rows) != 148 or len({p for _, p in rows}) != 148:
        raise ValueError('manifest count or uniqueness mismatch')
    tree = {}
    for record in git(args.repo, 'ls-tree', '-r', '-z', commit).split(b'\0'):
        if record:
            meta, path = record.split(b'\t', 1)
            mode, kind, sha = meta.decode().split()
            tree[path.decode('utf-8')] = (mode, kind, sha)
    counts = dict(PASS=0, MISSING=0, MISMATCH=0)
    for sha, path in rows:
        if not re.fullmatch(r'[0-9a-f]{40}', sha):
            raise ValueError('invalid expected hash')
        entry = tree.get(path)
        if entry is None:
            status = 'MISSING'
        elif entry[1:] != ('blob', sha) or entry[0] not in ('100644', '100755'):
            status = 'MISMATCH'
        else:
            data = git(args.repo, 'cat-file', 'blob', sha)
            actual = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data).hexdigest()
            status = 'PASS' if actual == sha else 'MISMATCH'
        counts[status] += 1
        if status != 'PASS':
            print(status, path)
    print('Commit:', commit)
    print(f"{counts['PASS']}/148 files byte-verified; missing={counts['MISSING']}; mismatch={counts['MISMATCH']}")
    print('ARTIFACTS_PASS' if counts['PASS'] == 148 else 'ARTIFACTS_INCOMPLETE')
    print('CHAT_HISTORY: NOT VERIFIED BY THIS TOOL')
    return 0 if counts['PASS'] == 148 else 1


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        print('AUDIT_ERROR:', exc, file=sys.stderr)
        sys.exit(2)
