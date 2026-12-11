#!/usr/bin/env python3
"""Extract exactly one ChatGPT export conversation; preserve the complete mapping.
Private local output only. Never uploads, redacts, or declares history complete.
"""
import argparse, hashlib, json, sys, zipfile
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True,
                       separators=(',', ':'), allow_nan=False) + '\n').encode('utf-8')


def load(source):
    if zipfile.is_zipfile(source):
        with zipfile.ZipFile(source) as z:
            names = [n for n in z.namelist() if n.rsplit('/', 1)[-1] == 'conversations.json']
            if len(names) != 1:
                raise ValueError('expected exactly one conversations.json; split exports are not supported')
            raw = z.read(names[0])
    else:
        raw = source.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, list) or not all(isinstance(x, dict) for x in data):
        raise ValueError('expected conversation array')
    return raw, data


def get_id(c):
    return c.get('id') or c.get('conversation_id')


def inspect(c):
    mapping = c.get('mapping')
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError('missing conversation mapping')
    for key, node in mapping.items():
        if not isinstance(node, dict):
            raise ValueError('invalid mapping node')
        parent = node.get('parent')
        children = node.get('children', [])
        if not isinstance(children, list) or (parent is not None and parent not in mapping):
            raise ValueError('invalid parent or children: ' + key)
        if parent is not None and key not in mapping[parent].get('children', []):
            raise ValueError('nonreciprocal parent: ' + key)
        for child in children:
            if child not in mapping or mapping[child].get('parent') != key:
                raise ValueError('nonreciprocal child: ' + key)
    done = set()
    for key in mapping:
        chain = set()
        while key is not None and key not in done:
            if key in chain:
                raise ValueError('cycle in mapping')
            chain.add(key)
            key = mapping[key].get('parent')
        done.update(chain)
    current = c.get('current_node')
    if current is not None and current not in mapping:
        raise ValueError('missing current_node')
    messages = [n['message'] for n in mapping.values() if isinstance(n.get('message'), dict)]
    roles = {}
    for msg in messages:
        role = (msg.get('author') or {}).get('role', 'unknown')
        roles[role] = roles.get(role, 0) + 1
    return {'nodes': len(mapping), 'messages': len(messages), 'roles': roles,
            'leaves': sum(not n.get('children') for n in mapping.values())}


def select(data, ident):
    matches = [c for c in data if get_id(c) == ident]
    if len(matches) != 1:
        raise ValueError('conversation ID must match exactly one object')
    return matches[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action', choices=['list', 'extract', 'verify'])
    p.add_argument('--source', required=True, type=Path)
    p.add_argument('--id')
    p.add_argument('--out', type=Path)
    p.add_argument('--title-contains', default='')
    args = p.parse_args()
    raw, data = load(args.source)
    if args.action == 'list':
        for c in data:
            title = str(c.get('title') or '')
            if args.title_contains.casefold() in title.casefold():
                print(json.dumps({'id': get_id(c), 'title': title}, ensure_ascii=False))
        return 0
    if not args.id or not args.out:
        p.error('extract/verify require --id and --out')
    obj = select(data, args.id)
    counts = inspect(obj)
    payload = canonical(obj)
    manifest = {'source_conversations_sha256': sha(raw), 'conversation_id': args.id,
                'conversation_canonical_sha256': sha(payload), 'counts': counts,
                'scope': 'one exported conversation object; all mapping nodes retained',
                'attachment_bytes': 'NOT_VERIFIED', 'export_completeness': 'NOT_ESTABLISHED',
                'publication_review': 'NOT_RUN'}
    if args.action == 'extract':
        args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
        (args.out / 'conversation.json').write_bytes(payload)
        (args.out / 'manifest.json').write_bytes(canonical(manifest))
    if (args.out / 'conversation.json').read_bytes() != payload:
        raise ValueError('conversation bytes mismatch')
    if (args.out / 'manifest.json').read_bytes() != canonical(manifest):
        raise ValueError('manifest mismatch')
    print(json.dumps(counts, ensure_ascii=False))
    print('PASS: selected export object and manifest match; attachments and overall history NOT VERIFIED')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        print('INCOMPLETE:', exc, file=sys.stderr)
        sys.exit(1)
