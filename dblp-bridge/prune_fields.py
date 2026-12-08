#!/usr/bin/env python3
"""Keep only the fields needed to identify a citation unambiguously.

Usage: prune_fields.py refs.bib   (rewrites in place)
article:        author title journal volume number pages year doi
inproceedings:  author title booktitle year doi  (no volume or pages)
other types:    author title booktitle journal volume number pages year doi howpublished note
url is kept only when there is no doi.
"""
import re, sys

KEEP = {
    'article': ['author', 'title', 'journal', 'volume', 'number', 'pages', 'year', 'doi'],
    'inproceedings': ['author', 'title', 'booktitle', 'year', 'doi'],  # no volume/pages for conference papers
}
DEFAULT = ['author', 'title', 'booktitle', 'journal', 'volume', 'number', 'pages',
           'year', 'doi', 'howpublished', 'note', 'publisher']

def fields(body):
    out, i = [], 0
    for m in re.finditer(r'(\w+)\s*=\s*', body):
        if m.start() < i:
            continue
        j = m.end()
        if body[j] == '{':
            d, k = 0, j
            while True:
                d += {'{': 1, '}': -1}.get(body[k], 0)
                if d == 0:
                    break
                k += 1
            val, i = body[j:k + 1], k + 1
        else:
            k = re.match(r'[^,\n]*', body[j:]).end() + j
            val, i = body[j:k].strip(), k
        out.append((m.group(1).lower(), val))
    return out

def prune(entry):
    m = re.match(r'@(\w+)\s*\{\s*([^,]+),(.*)\}\s*$', entry, re.S)
    if not m:
        return entry
    typ, key, body = m.group(1).lower(), m.group(2), m.group(3)
    fs = dict(fields(body))
    keep = list(KEEP.get(typ, DEFAULT))
    if 'doi' not in fs:
        keep.append('url')
    lines = [f'  {f:<12} = {fs[f]}' for f in keep if f in fs]
    return f'@{m.group(1)}{{{key},\n' + ',\n'.join(lines) + '\n}'

path = sys.argv[1]
src = open(path).read()
entries = [e.strip() for e in re.split(r'\n(?=@)', src) if e.strip()]
open(path, 'w').write('\n\n'.join(prune(e) for e in entries) + '\n')
