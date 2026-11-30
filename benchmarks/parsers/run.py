#!/usr/bin/env python3
"""Parser benchmark: ours (jsparse) against Oxc, SWC and esbuild natively, and acorn, meriyah, Babel,
TypeScript, SWC, Oxc and esbuild through their JavaScript APIs. Every parser is timed the same way:

  - each big file, every parser in a fresh process: three untimed parses, then the best and the
    median of ROUNDS timed ones;
  - each corpus, every parser in a fresh process: every file read and its goal settled (a module,
    else a script; ours: a script, else with top-level `await`, as the bundler parses), then one timed
    parse of each file;
  - all of it PASSES times, every parser once per file and corpus in each pass, so load from
    elsewhere on the machine falls on every parser alike: each parser's best pass is kept;
  - peak memory parsing typescript.js once.

A tree is let go after its clock stops (Node's collector runs when it runs). Ours is also timed
parsing then checking early errors on the big files. esbuild's parser visits as it parses: it binds
scopes and folds constants, as a build does. Results go to out/results.json and out/results.md.
  usage: run.py [--ours BIN] [--vscode DIR] [--rounds N] [--passes N] [--render]
Needs: a jsparse built -O3, `npm ci` here, cargo, go."""
import argparse, json, os, platform, re, shutil, subprocess, sys, tempfile, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = HERE + '/out'
NM = HERE + '/node_modules'
JS_API = ['acorn', 'meriyah', 'babel', 'typescript', 'swc', 'oxc', 'oxc-raw', 'esbuild']
JS_ONLY = {'acorn', 'meriyah'}
NODE = ['node', '--max-old-space-size=16000', HERE + '/bench.mjs']
TS_VERSION = json.load(open(NM + '/typescript/package.json'))['version'] if os.path.exists(NM + '/typescript') else None
CHECKER = f'https://raw.githubusercontent.com/microsoft/TypeScript/v{TS_VERSION}/src/compiler/checker.ts'
# The big files, from the packages package.json pins.
BIG_JS = ['typescript/lib/typescript.js', 'echarts/dist/echarts.js', 'react-dom/cjs/react-dom-client.development.js',
          'three/build/three.core.js', 'vue/dist/vue.global.js', 'd3/dist/d3.js', 'lodash/lodash.js', 'moment/moment.js']
# The JavaScript corpus: every .js, .cjs and .mjs file these installs have.
TREES = ['tests', 'benchmarks/bundlers', 'benchmarks/parsers']

ap = argparse.ArgumentParser()
ap.add_argument('--ours', default=ROOT + '/out/bin-o3/jsparse')
ap.add_argument('--vscode', help='a VS Code checkout: its four biggest sources, and all of them as a corpus')
ap.add_argument('--rounds', type=int, default=15)
ap.add_argument('--passes', type=int, default=3)
ap.add_argument('--render', action='store_true', help='only write out/results.md from out/results.json')
args = ap.parse_args()
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- the table
NAMES = [('native oxc', 'Oxc (Rust)'), ('js oxc-raw', 'Oxc, raw transfer (JS API)'), ('native swc', 'SWC (Rust)'),
         ('ours', '**ours**'), ('ours (parse + early errors)', 'ours, parse + early errors'),
         ('native esbuild', 'esbuild (Go)'), ('native esbuild (1 thread)', 'esbuild (Go, one thread)'),
         ('js meriyah', 'meriyah'), ('js acorn', 'acorn'), ('js esbuild', 'esbuild transform (JS API, parses and prints)'),
         ('js babel', 'Babel'), ('js typescript', 'TypeScript'), ('js oxc', 'Oxc, JSON (JS API)'), ('js swc', 'SWC (JS API)')]

def render(results):
    files, corpus = results['files'], results['corpus']
    big_js = [f for f in files if not f.endswith('.ts')]
    big_ts = [f for f in files if f.endswith('.ts')]
    def mbs(fs, name):
        rows = [files[f].get(name) for f in fs]
        if not fs or any(r is None for r in rows): return None
        return sum(r['bytes'] for r in rows) / sum(r['best_us'] for r in rows)
    def cmbs(c, name):
        r = corpus.get(c, {}).get(name)
        return r and r['bytes'] / r['us']
    mb = lambda fs: sum(next(r for r in files[f].values() if r)['bytes'] for f in fs) / 1e6
    cols = [(f'big JS ({len(big_js)} files, {mb(big_js):.0f} MB)', lambda n: mbs(big_js, n)),
            (f'big TS ({len(big_ts)} files, {mb(big_ts):.0f} MB)', lambda n: mbs(big_ts, n))]
    for c, r in corpus.items():
        # The corpus as given: what the parser that failed fewest files read.
        whole = max((v for v in r.values() if v), key=lambda v: (v['files'], v['bytes']))
        cols.append((f"{c} ({whole['files'] + whole['failed']:,} files, {whole['bytes'] / 1e6:.0f} MB)", (lambda c: lambda n: cmbs(c, n))(c)))
    cols = [(h, f) for h, f in cols if any(f(n) for n, _ in NAMES)]
    out = ['| Parser | ' + ' | '.join(h for h, _ in cols) + ' | peak memory, typescript.js |',
           '|---' * (len(cols) + 2) + '|']
    order = sorted(NAMES, key=lambda nl: -(cols[0][1](nl[0]) or 0))
    for name, label in order:
        cells = [cols[i][1](name) for i in range(len(cols))]
        if not any(cells): continue
        m = results['memory'].get(name)
        out.append(f'| {label} | ' + ' | '.join('' if c is None else f'{c:.1f}' for c in cells)
                   + f" | {'' if not m else f'{m / 2**20:,.0f} MB'} |")
    ts = next((f for f in files if f.endswith('typescript.js')), None)
    if ts:
        out.append('')
        by_time = sorted((nl for nl in NAMES if files[ts].get(nl[0])), key=lambda nl: files[ts][nl[0]]['best_us'])
        parts = [f"{label.strip('*')} {files[ts][name]['best_us'] / 1000:.0f} ms" for name, label in by_time]
        out.append(f"typescript.js ({next(r for r in files[ts].values() if r)['bytes'] / 1e6:.1f} MB), best parse: " + '; '.join(parts) + '.')
    return '\n'.join(out) + '\n'

if args.render:
    results = json.load(open(OUT + '/results.json'))
    open(OUT + '/results.md', 'w').write(render(results)); print(render(results)); sys.exit()

def write_list(name, paths):
    with open(f'{OUT}/{name}', 'w') as f: f.write('\n'.join(paths) + '\n')
    return f'{OUT}/{name}'

def lines(f): return [l for l in open(f).read().split('\n') if l]

# ---------------------------------------------------------------- the parsers, built
OURS = os.path.abspath(args.ours)
subprocess.run(['cargo', 'build', '--release', '--quiet'], cwd=HERE + '/rust', check=True)
esbuild_version = json.load(open(NM + '/esbuild/package.json'))['version']
src = OUT + '/esbuild-src'
ESBUILD = f'{OUT}/esbuild-parsebench-{esbuild_version}'
if not os.path.exists(ESBUILD):
    # esbuild's parser is internal to its module: the driver is built inside a copy of it.
    info = json.loads(subprocess.run(['go', 'mod', 'download', '-json', f'github.com/evanw/esbuild@v{esbuild_version}'],
                                     cwd=OUT, capture_output=True, text=True, env=dict(os.environ, GOFLAGS='-mod=mod'), check=True).stdout)
    shutil.rmtree(src, ignore_errors=True); shutil.copytree(info['Dir'], src)
    subprocess.run(['chmod', '-R', 'u+w', src], check=True)
    os.makedirs(src + '/cmd/parsebench'); shutil.copy(HERE + '/esbuild/main.go', src + '/cmd/parsebench/main.go')
    subprocess.run(['go', 'build', '-o', ESBUILD, './cmd/parsebench'], cwd=src, check=True)
RUST = HERE + '/rust/target/release/parsebench'

# ---------------------------------------------------------------- what they parse
os.makedirs(HERE + '/data', exist_ok=True)
checker = f'{HERE}/data/checker-{TS_VERSION}.ts'
if not os.path.exists(checker): urllib.request.urlretrieve(CHECKER, checker)
big_ts = [checker]
js = sorted(os.path.join(d, f) for t in TREES for d, _, fs in os.walk(f'{ROOT}/{t}/node_modules')
            for f in fs if re.search(r'\.(c|m)?js$', f) and os.path.isfile(os.path.join(d, f)))
corpora = [('node_modules JS', write_list('js-corpus.list', js))]
if args.vscode:
    ts = sorted(os.path.join(d, f) for d, _, fs in os.walk(args.vscode + '/src') for f in fs if f.endswith('.ts') and not f.endswith('.d.ts'))
    real = [p for p in ts if '/test/' not in p and '.test.' not in p]
    big_ts += sorted(real, key=lambda p: -os.path.getsize(p))[:4]
    corpora.append(('VS Code TS', write_list('ts-corpus.list', ts)))
files = [f'{NM}/{f}' for f in BIG_JS] + big_ts

def one(path):
    fd, name = tempfile.mkstemp(suffix='.list', dir=OUT); os.write(fd, (path + '\n').encode()); os.close(fd)
    return name

def out(cmd, env=None):
    r = subprocess.run(cmd, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    if r.returncode: print(f'  {cmd[0]} {cmd[1:3]} exited {r.returncode}: {r.stderr.strip()[-400:]}', flush=True)
    return r.stdout

def ours_corpus(lst):
    # The goals are settled in a process of their own, so the timed one reads them with the files.
    goals = lst + '.goals'
    with open(goals, 'w') as g: subprocess.run([OURS, 'goals', lst], stdout=g, check=True)
    return out([OURS, 'corpus', goals])

runners = {
    'ours': lambda l, r, w: out([OURS, 'bench', l, str(r)]) if w else ours_corpus(l),
    'native oxc': lambda l, r, w: out([RUST, 'oxc', l, str(r), str(w)]),
    'native swc': lambda l, r, w: out([RUST, 'swc', l, str(r), str(w)]),
    'native esbuild (1 thread)': lambda l, r, w: out([ESBUILD, l, str(r), str(w)], {'GOMAXPROCS': '1'}),
    'native esbuild': lambda l, r, w: out([ESBUILD, l, str(r), str(w)]),
}
for p in JS_API:
    runners['js ' + p] = (lambda p: lambda l, r, w: out(NODE + [p, l, str(r), str(w)]))(p)

def versions():
    v = {p: json.load(open(f'{NM}/{p}/package.json'))['version'] for p in
         ['acorn', 'meriyah', '@babel/parser', 'typescript', '@swc/core', 'oxc-parser', 'esbuild']}
    lock = open(HERE + '/rust/Cargo.lock').read()
    for c in ['oxc_parser', 'swc_ecma_parser']:
        v[c] = re.search(rf'name = "{c}"\nversion = "([^"]+)"', lock).group(1)
    v['node'] = subprocess.run(['node', '--version'], capture_output=True, text=True).stdout.strip()
    v['ours'] = subprocess.run(['git', 'rev-parse', '--short', 'HEAD'], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    cpu = platform.processor()
    if os.path.exists('/proc/cpuinfo'):
        cpu = re.search(r'model name\s*:\s*(.*)', open('/proc/cpuinfo').read()).group(1)
    elif sys.platform == 'darwin':
        cpu = subprocess.run(['sysctl', '-n', 'machdep.cpu.brand_string'], capture_output=True, text=True).stdout.strip()
    v['machine'] = f'{platform.system()} {platform.machine()}, {cpu}'
    return v

results = {'versions': versions(), 'files': {}, 'corpus': {}, 'memory': {}, 'load': []}
print(results['versions'], flush=True)

def keep(row, name, r, key):
    """A parser's result kept from its best pass so far; None once it has failed."""
    if name in row and row[name] is None: return
    if r is None or name not in row or r[key] < row[name][key]: row[name] = r

def load(): return os.getloadavg()[0] if hasattr(os, 'getloadavg') else None

for p in range(args.passes):
    results['load'].append(load())
    print(f'pass {p + 1} of {args.passes}, load {results["load"][-1]:.1f}', flush=True)
    # ------------------------------------------------------------ big files
    for f in files:
        lst = one(f)
        row = results['files'].setdefault(f, {})
        for name, run in runners.items():
            if f.endswith('.ts') and name.split()[-1] in JS_ONLY: continue
            m = re.search(r'^BENCH \S+ (\d+) (\d+) (\d+)(?: (\d+) (\d+))?$', run(lst, args.rounds, 3), re.M)
            if not m: keep(row, name, None, 'best_us'); continue
            size, best, med = int(m.group(1)), int(m.group(2)), int(m.group(3))
            keep(row, name, {'bytes': size, 'best_us': best, 'median_us': med}, 'best_us')
            if name == 'ours':
                keep(row, 'ours (parse + early errors)', {'bytes': size, 'best_us': best + int(m.group(4)), 'median_us': med + int(m.group(5))}, 'best_us')
        os.unlink(lst)
        print(' ', os.path.basename(f), {k: (v or {}).get('best_us') for k, v in row.items()}, flush=True)
    # ------------------------------------------------------------ corpora: one timed pass each
    for corpus, lst in corpora:
        row = results['corpus'].setdefault(corpus, {})
        for name, run in runners.items():
            if corpus == 'VS Code TS' and name.split()[-1] in JS_ONLY: continue
            m = re.search(r'CORPUS \S+ files (\d+) failed (\d+) bytes (\d+) us (\d+)', run(lst, 1, 0))
            keep(row, name, m and {'files': int(m.group(1)) - int(m.group(2)), 'failed': int(m.group(2)),
                                   'bytes': int(m.group(3)), 'us': int(m.group(4))}, 'us')
        print(' ', corpus, {k: v and (round(v['bytes'] / v['us'], 1), v['failed']) for k, v in row.items()}, flush=True)

# ---------------------------------------------------------------- peak memory, typescript.js once
def rss(cmd, env=None):
    if sys.platform == 'darwin':
        r = subprocess.run(['/usr/bin/time', '-l'] + cmd, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
        m = re.search(r'(\d+)\s+maximum resident set size', r.stderr)
        return int(m.group(1)) if m else None
    r = subprocess.run(['/usr/bin/time', '-v'] + cmd, capture_output=True, text=True, env=dict(os.environ, **(env or {})))
    m = re.search(r'Maximum resident set size \(kbytes\): (\d+)', r.stderr)
    return int(m.group(1)) * 1024 if m else None

lst = one(files[0])
results['memory'] = {'ours': rss([OURS, 'parse', lst, '1']),
                     'native oxc': rss([RUST, 'oxc', lst, '1', '0']), 'native swc': rss([RUST, 'swc', lst, '1', '0']),
                     'native esbuild': rss([ESBUILD, lst, '1', '0'])}
for p in JS_API: results['memory']['js ' + p] = rss(NODE + [p, lst, '1', '0'])
os.unlink(lst)
print('peak MB', {k: v and v >> 20 for k, v in results['memory'].items()})
json.dump(results, open(OUT + '/results.json', 'w'), indent=1)
open(OUT + '/results.md', 'w').write(render(results))
print(render(results))
