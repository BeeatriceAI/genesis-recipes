#!/usr/bin/env python3
"""Check every SHA256SUMS*.txt file in this repository. Stdlib only.
Usage (from the repository root): python3 tools/verify_all.py [folder]
Each line is `<sha256>  <path relative to the sums file>`. Files are hashed as raw bytes, so line endings matter:
`.gitattributes` switches off git's conversion (the CSV files use CRLF in places).
Every non-Markdown file under recipes/, menus/, raw/ and charts/ must also be listed in some sums file (UNLISTED otherwise),
and so must every data file (see DATA) in the rest of the repository, except in dot folders and Python environments.
Exit code 0 only if at least one file was checked, every listed file exists and matches, and no data file is unlisted.
This cannot detect someone who changes a file and its hash together, and Markdown added without a hash is not reported. Folders with no sums file are listed at the end (info only)."""
import hashlib, os, sys
FOLDERS = ('recipes', 'menus', 'raw', 'charts')
DATA = ('.csv', '.tsv', '.json', '.jsonl', '.ndjson', '.txt', '.log', '.xml', '.parquet', '.xlsx', '.gz', '.zip')
def is_sums(f): return f.upper().startswith('SHA256SUMS') and f.lower().endswith('.txt')
root = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = bad = missing = nfiles = 0
sums_dirs = set()
listed = set()
for d, dirs, files in os.walk(root):
    dirs[:] = [x for x in dirs if x != '.git']
    for f in files:
        if is_sums(f):
            sums_dirs.add(d); nfiles += 1
            for line in open(os.path.join(d, f), encoding='utf-8', errors='replace'):
                line = line.rstrip('\r\n')
                if not line.strip(): continue
                h, _, name = line.partition(' ')
                name = name.lstrip(' *')
                p = os.path.join(d, name)
                listed.add(os.path.normpath(p))
                if not os.path.isfile(p):
                    print('MISSING', p); missing += 1; continue
                got = hashlib.sha256(open(p, 'rb').read()).hexdigest()
                if got == h.lower(): ok += 1
                else: print('MISMATCH', p); bad += 1
unlisted = 0
for d, dirs, files in os.walk(root):
    top = os.path.relpath(d, root).split(os.sep)[0]
    if top in FOLDERS:
        dirs[:] = [x for x in dirs if x != '__pycache__']
    else:
        dirs[:] = [x for x in dirs if x != '__pycache__' and x[0] != '.' and not os.path.exists(os.path.join(d, x, 'pyvenv.cfg'))]
    for f in sorted(files):
        p = os.path.join(d, f)
        wanted = not f.lower().endswith('.md') if top in FOLDERS else f.lower().endswith(DATA)
        if wanted and not is_sums(f) and os.path.normpath(p) not in listed:
            print('UNLISTED', p); unlisted += 1
print(f'{nfiles} sums files, {ok} files OK, {bad} mismatched, {missing} missing')
if unlisted: print(f'{unlisted} data files are in no SHA256SUMS file')
rec = os.path.join(root, 'recipes')
if os.path.isdir(rec):
    for r in sorted(os.listdir(rec)):
        p = os.path.join(rec, r)
        if os.path.isdir(p) and not any(x in sums_dirs for x in (p, os.path.join(p, 'raw'))):
            print('INFO no SHA256SUMS in', p)
if not ok + bad + missing: print('NOTHING CHECKED in', root)
sys.exit(0 if ok and not bad and not missing and not unlisted else 1)
