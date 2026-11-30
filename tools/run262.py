#!/usr/bin/env python3
"""test262 through the parser: every test under test/, written out as the parser reads it (a
module named *.module.js), and as test262 runs it: in sloppy mode unless it is only strict, and in
strict mode, with "use strict" in front, unless it is a module, raw or only sloppy. Each is checked
with `jsparse accepted`, which prints the files it accepts. A test whose metadata says it fails to
parse (negative, phase parse or early) must be refused; every other one accepted. Fixtures are
left out. Prints {"cases", "rejects_valid", "accepts_invalid"} and writes the two lists beside it.
  usage: run262.py JSPARSE TEST262_DIR WORK_DIR [--only SUBSTRING]"""
import argparse, json, os, re, subprocess

ap = argparse.ArgumentParser()
ap.add_argument('jsparse')
ap.add_argument('test262')
ap.add_argument('work')
ap.add_argument('--only', help='only tests whose path has this in it')
args = ap.parse_args()
os.makedirs(args.work, exist_ok=True)

def meta(text):
    m = re.search(r'/\*---(.*?)---\*/', text, re.S)
    return m.group(1) if m else ''

cases = []
for d, _, fs in os.walk(os.path.join(args.test262, 'test')):
    for f in sorted(fs):
        path = os.path.join(d, f)
        if not f.endswith('.js') or '_FIXTURE' in f or (args.only and args.only not in path): continue
        cases.append(path)
cases.sort()

listed, expect = [], {}
for i, path in enumerate(cases):
    text = open(path, encoding='utf-8', errors='surrogateescape').read()
    m = meta(text)
    flags = re.search(r'flags:\s*\[([^\]]*)\]', m)
    flags = {x.strip() for x in flags.group(1).split(',')} if flags else set()
    negative = re.search(r'negative:\s*\n\s*phase:\s*(\w+)', m)
    invalid = bool(negative) and negative.group(1) in ('parse', 'early')
    module = 'module' in flags
    modes = ['module'] if module else ['sloppy', 'strict'] if 'raw' not in flags else ['sloppy']
    if 'onlyStrict' in flags and not module: modes = ['strict']
    if 'noStrict' in flags: modes = [x for x in modes if x != 'strict']
    for mode in modes:
        out = os.path.join(args.work, f'{i}.{mode}.module.js' if module else f'{i}.{mode}.js')
        with open(out, 'w', encoding='utf-8', errors='surrogateescape') as w:
            w.write(('"use strict";\n' if mode == 'strict' else '') + text)
        listed.append(out)
        expect[out] = (f'{path} ({mode})', invalid)

lst = os.path.join(args.work, 'cases.list')
open(lst, 'w').write('\n'.join(listed) + '\n')
r = subprocess.run([args.jsparse, 'accepted', lst], capture_output=True, text=True)
accepted = {l[3:] for l in r.stdout.split('\n') if l.startswith('OK ')}
if not re.search(r'^parsed \d+ failed \d+$', r.stdout, re.M):
    raise SystemExit(f'jsparse did not finish: {r.stderr.strip()[-400:]}')
rejects_valid = sorted(expect[p][0] for p in listed if not expect[p][1] and p not in accepted)
accepts_invalid = sorted(expect[p][0] for p in listed if expect[p][1] and p in accepted)
open(os.path.join(args.work, 'rejects-valid.txt'), 'w').write('\n'.join(rejects_valid) + '\n')
open(os.path.join(args.work, 'accepts-invalid.txt'), 'w').write('\n'.join(accepts_invalid) + '\n')
print(json.dumps({'cases': len(listed), 'rejects_valid': len(rejects_valid), 'accepts_invalid': len(accepts_invalid)}))
