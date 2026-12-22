#!/usr/bin/env python3
"""Check every SHA256SUMS*.txt file in this repository. Stdlib only.
Usage (from the repository root): python3 tools/verify_all.py [folder]
Each line is `<sha256>  <path relative to the sums file>`. Files are hashed as raw bytes, so line endings matter:
`.gitattributes` switches off git's conversion (the CSV files use CRLF in places).
Exit code 0 only if at least one file was checked and every listed file exists and matches. Folders with no sums file are listed at the end (info only)."""
import hashlib, os, sys
root = sys.argv[1] if len(sys.argv) > 1 else '.'
ok = bad = missing = nfiles = 0
sums_dirs = set()
for d, dirs, files in os.walk(root):
    dirs[:] = [x for x in dirs if x != '.git']
    for f in files:
        if f.upper().startswith('SHA256SUMS') and f.lower().endswith('.txt'):
            sums_dirs.add(d); nfiles += 1
            for line in open(os.path.join(d, f), encoding='utf-8', errors='replace'):
                line = line.rstrip('\r\n')
                if not line.strip(): continue
                h, _, name = line.partition(' ')
                name = name.lstrip(' *')
                p = os.path.join(d, name)
                if not os.path.isfile(p):
                    print('MISSING', p); missing += 1; continue
                got = hashlib.sha256(open(p, 'rb').read()).hexdigest()
                if got == h.lower(): ok += 1
                else: print('MISMATCH', p); bad += 1
print(f'{nfiles} sums files, {ok} files OK, {bad} mismatched, {missing} missing')
rec = os.path.join(root, 'recipes')
if os.path.isdir(rec):
    for r in sorted(os.listdir(rec)):
        p = os.path.join(rec, r)
        if os.path.isdir(p) and not any(x in sums_dirs for x in (p, os.path.join(p, 'raw'))):
            print('INFO no SHA256SUMS in', p)
if not ok + bad + missing: print('NOTHING CHECKED in', root)
sys.exit(0 if ok and not bad and not missing else 1)
