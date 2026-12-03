#!/usr/bin/env python3
# Build times, every way a build is run, for several bundlers side by side. For each app, in a copy
# of the tests (apps and node_modules) under out/bench, so nothing it edits is the tests'.
#
#   one-shot                        a fresh process, no cache
#   one-shot --minify               the same, minified
#   cache: cold                     a fresh process, its persistent cache empty (and written)
#   cache: warm, unchanged          a fresh process, the cache as the last run left it, nothing edited
#   cache: warm, one edit           a fresh process, one module edited since the last run
#   watch: first build              a long-running process's first build, no cache
#   watch: first build, warm cache  the same, from a cache that is up to date
#   watch: rebuild, own time        after one module is edited, the rebuild as the tool times it
#   watch: rebuild, edit → output   after one module is edited, from the moment the edit is written
#                                   until the output on disk has it (Turbopack dev: until it serves
#                                   it), the tool noticing the edit included
#
# Fresh processes are timed from outside (wall time, instructions retired, peak memory: /usr/bin/time
# -l on macOS, perf stat and GNU time on Linux). A first build while watching is timed from the
# process's start until it has written its output, and also as the tool times it ("build").
#
# Tools, as NAME=KIND:PATH[:FLAG,FLAG] (KIND esb when left out; FLAGs are given to every run of an esb):
#   esb        this bundler. --watch with --watch-interval=5; own time is its "[watch] build" line.
#   esbuild    PATH is the esbuild package's directory. One-shot runs its command line. No cache. Own
#              time is ctx.rebuild() timed in its process; edit → output is ctx.watch() (esbuild polls).
#   turbopack  PATH is turbopack-cli (benchmarks/bundlers/turbopack-cli-cache.patch, which makes its
#              --persistent-caching work as Next.js's does). One-shot is `build --target browser`
#              (--no-minify unless minifying; never source maps). The cache rows are `build
#              --persistent-caching`. Watch is `dev --eager-compile --log-detail`: the first build is
#              until every chunk its page names is served; own time is dev's "event" line for the
#              update; edit → output, until the served chunk has the edit. With the flag build-watch
#              (turbopack:PATH:build-watch), only the watch rows, of `build --watch` instead of dev:
#              until the output on disk has the edit.
#   vite       PATH is the vite package's directory (Vite 8: Rolldown bundles, Oxc minifies). Its build
#              API; watch is `build.watch` (tools/bench-vite.mjs). No persistent cache.
#   rolldown   PATH is the rolldown package's directory, used on its own (tools/bench-rolldown.mjs).
#   webpack, rspack   PATH is webpack's or @rspack/core's directory (tools/bench-pack.mjs). The cache
#              rows use the persistent cache (webpack's filesystem cache, Rspack's persistent cache);
#              compiler.watch() for watching. Told to check node_modules as any other file.
#   bun        PATH is the bun executable. `bun build`; `bun build --watch`. No cache.
#
# Each cell is the median of the runs, with the least and most beside it.
#   usage: bench.py [--runs=N] [--apps=zod,three,...] [--out=FILE.md] NAME=[KIND:]PATH...
#   apps: any of tests/apps (zod, three, datefns, rx, …); manyzod: twelve copies of zod; large: an
#   application of 10,000 generated modules over 128 shared ones (and 32 reports between them and
#   the entry), the edit to one of its own modules
import gzip, json, os, re, shutil, signal, socket, statistics, subprocess, sys, threading, time, urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(REPO, "tests")
WORK = os.path.join(REPO, "out", "bench")
BUILD = re.compile(r"\[watch\] build (\d+): ([\d.]+) ms, (\d+) memo answers computed")
SAVED = ("[cache] saved in", "[cache] nothing new to save")
KINDS = ("esb", "esbuild", "turbopack", "vite", "rolldown", "webpack", "rspack", "bun")
USAGE = "usage: bench.py [--runs=N] [--apps=zod,three,...] [--out=FILE.md] [--from=RESULTS.json,...] NAME=[KIND:]PATH..."

runs, apps, out_md, tools, saved = 5, ["zod", "three", "datefns", "manyzod"], None, [], []
for a in sys.argv[1:]:
    if a.startswith("--runs="): runs = int(a[7:])
    # --from: no runs; the tables of runs saved before (results.json), a later file's tools replacing
    # an earlier one's in each app it has. The tools named are the columns.
    elif a.startswith("--from="): saved = a[7:].split(",")
    elif a.startswith("--apps="): apps = a[7:].split(",")
    elif a.startswith("--out="): out_md = a[6:]
    elif "=" in a:
        name, spec = a.split("=", 1)
        kind, path = spec.split(":", 1) if spec.split(":", 1)[0] in KINDS else ("esb", spec)
        # esb:PATH:FLAG,FLAG: flags every one of its runs is given, such as --pipeline=full.
        path, _, flags = path.partition(":")
        tools.append((name, kind, os.path.abspath(path), [f for f in flags.split(",") if f]))
    else: sys.exit(USAGE)
if not any(k == "esb" for _, k, _, _ in tools): sys.exit(USAGE + "\n(at least one esb, which finds the module to edit)")

def write(root, rel, text):
    """A whole file, moved into place, so a watcher never reads half of it."""
    staged = os.path.join(WORK, ".staged")
    with open(staged, "w") as f: f.write(text)
    os.replace(staged, os.path.join(root, rel))

LARGE_FEATURES, LARGE_SHARED, LARGE_REPORTS = 10000, 128, 32

def generate_large(root):
    """An application of its own modules: 10,000 features, each over two of 128 shared modules, all
    reached from one entry through 32 reports. The edit is to a feature, which no package.json calls
    side-effect free."""
    os.makedirs(os.path.join(root, "features")); os.makedirs(os.path.join(root, "shared"))
    with open(os.path.join(root, "package.json"), "w") as f: f.write('{"type":"module","private":true}\n')
    for i in range(LARGE_SHARED):
        with open(os.path.join(root, "shared", f"policy-{i}.js"), "w") as f:
            f.write(f'export function weight(input) {{ return input.priority * {i + 1} + input.budget % {i + 7}; }}\n'
                    f'export const label = "policy {i}";\n')
    for i in range(LARGE_FEATURES):
        with open(os.path.join(root, "features", f"feature-{i}.js"), "w") as f:
            f.write(f'import {{weight as owner}} from "../shared/policy-{i % LARGE_SHARED}.js";\n'
                    f'import {{weight as category}} from "../shared/policy-{(i // 32) % LARGE_SHARED}.js";\n'
                    f'export function score(input) {{ return owner(input) + category(input) + {i} % 19; }}\n'
                    f'export function explain(input) {{ return "FEATURE_EXPLANATION_{i}:" + score(input); }}\n')
    # 32 reports, each over every 32nd feature (as tools/scale-check.py lays it out), and one entry
    # over the reports. One entry summing all 10,000 in a row makes SWC's minifier (Turbopack's,
    # Rspack's) fold them into one expression it recurses through until its stack overflows.
    for r in range(LARGE_REPORTS):
        indexes = range(r, LARGE_FEATURES, LARGE_REPORTS)
        with open(os.path.join(root, f"report-{r}.js"), "w") as f:
            f.write("".join(f'import {{score as s{j}}} from "./features/feature-{j}.js";\n' for j in indexes))
            f.write(f"export function run(input) {{ return {'+'.join(f's{j}(input)' for j in indexes)}; }}\n")
    with open(os.path.join(root, "main.js"), "w") as f:
        f.write("".join(f'import {{run as r{r}}} from "./report-{r}.js";\n' for r in range(LARGE_REPORTS)))
        f.write("const input = {priority: 3, budget: 42000};\n")
        f.write(f"console.log({'+'.join(f'r{r}(input)' for r in range(LARGE_REPORTS))});\n")
    return "main.js", os.path.join("features", f"feature-{LARGE_FEATURES // 2}.js")

def prepare(app):
    """A fresh copy to build in: its root, its entry, and a module the bundle uses, to edit."""
    root = os.path.join(WORK, app)
    if os.path.exists(root): shutil.rmtree(root)
    os.makedirs(os.path.join(root, "out"))
    if app == "large":
        entry, module = generate_large(root)
        return root, entry, module
    if app == "manyzod":
        os.makedirs(os.path.join(root, "node_modules"))
        for i in range(1, 13):
            shutil.copytree(os.path.join(TESTS, "node_modules", "zod"), os.path.join(root, "node_modules", f"zod{i}"), symlinks=True)
        with open(os.path.join(root, "main.js"), "w") as f:
            for i in range(1, 13):
                f.write(f'import {{ z as z{i} }} from "zod{i}"; console.log(z{i}.string().parse("a{i}"));\n')
        entry = "main.js"
    else:
        shutil.copytree(os.path.join(TESTS, "apps"), os.path.join(root, "apps"), symlinks=True)
        shutil.copytree(os.path.join(TESTS, "node_modules"), os.path.join(root, "node_modules"), symlinks=True)
        entry = next(os.path.join("apps", f) for f in sorted(os.listdir(os.path.join(root, "apps"))) if f.split(".")[0] == app)
    if app in EDIT_IN:
        return root, entry, EDIT_IN[app][0]
    # A module from the middle of the bundle's sources.
    esb = next(p for _, k, p, _ in tools if k == "esb")
    p = subprocess.run([esb, entry, "--sourcemap", "--outfile=out/map.js"], cwd=root, capture_output=True, text=True)
    if p.returncode != 0: sys.exit(f"{app}: the build for its source map failed: {p.stderr[-1000:]}")
    sources = [s for s in json.load(open(os.path.join(root, "out", "map.js.map")))["sources"] if "node_modules/" in s]
    module = os.path.relpath(os.path.normpath(os.path.join(root, "out", sources[len(sources) // 2])), root)
    return root, entry, module

# Where an app's edit goes when the top of a module from the middle of its sources will not do: a
# file, and the text the new statement goes right after, inside a function the app calls. three's
# middle module is three.module.js, whose own code the app never runs (it only passes on what
# three.core.js exports): a bundler that skips such a module of a package with no side effects
# (Turbopack, webpack, Rspack, Rolldown, Vite) leaves the edit out, and one that keeps it as esbuild
# does (ours) has more to do. In Vector3's applyMatrix4, which the app calls, every bundler must
# keep it.
EDIT_IN = {"three": ("node_modules/three/build/three.core.js", "class Vector3 {", "\tapplyMatrix4( m ) {\n")}

def edit_at(app, original):
    """Where the new statement goes in the module: its top, or as `EDIT_IN` says."""
    if app not in EDIT_IN: return 0
    _, within, after = EDIT_IN[app]
    start = original.index(within)
    return original.index(after, start) + len(after)

edits, edit_offset = 0, 0
def edit(root, module, original, in_place=False):
    """The module with one new statement where the app's edits go, never the same twice: what it
    says. The Node harnesses put theirs at the same place (BENCH_EDIT_AT). Written whole and moved
    into place, or, `in_place`, written over the file as it is (see `bench_bun`)."""
    global edits
    edits += 1
    marker = f"bench edit {edits} {time.time_ns()}"
    text = original[:edit_offset] + f'console.log("{marker}");\n' + original[edit_offset:]
    if in_place:
        with open(os.path.join(root, module), "w") as f: f.write(text)
    else:
        write(root, module, text)
    return marker

MAC = sys.platform == "darwin"
PERF_OUT = os.path.join(WORK, ".perf")
PEAK_OUT = os.path.join(WORK, ".peak")

def measuring(cmd):
    """`cmd` run so that its instructions and peak memory can be read when it ends: under
    /usr/bin/time -l on macOS; on Linux under perf stat, and under GNU time inside it for its peak
    memory (perf's own, about 60 MB, is in the peak wait4 gives for perf)."""
    if MAC: return ["/usr/bin/time", "-l"] + cmd
    return ["perf", "stat", "-x,", "-e", "instructions", "-o", PERF_OUT, "--", "/usr/bin/time", "-f", "%M", "-o", PEAK_OUT] + cmd

def usage_of(err):
    """Instructions and peak bytes: from /usr/bin/time -l's report on macOS, from perf stat's and
    GNU time's on Linux."""
    if MAC:
        instr = re.search(r"(\d+)\s+instructions retired", err)
        peak = re.search(r"(\d+)\s+peak memory footprint", err)
        return (int(instr.group(1)) if instr else None), (int(peak.group(1)) if peak else None)
    instr = None
    for line in open(PERF_OUT).read().splitlines():
        f = line.split(",")
        if len(f) > 2 and f[2].startswith("instructions") and f[0].isdigit(): instr = int(f[0])
    kb = [l for l in open(PEAK_OUT).read().splitlines() if l.strip().isdigit()] if os.path.exists(PEAK_OUT) else []
    if os.path.exists(PEAK_OUT): os.remove(PEAK_OUT)
    return instr, (int(kb[-1]) * 1024 if kb else None)

def timed(cmd, root, env=None):
    """A fresh process, from outside: wall seconds, instructions, peak bytes."""
    t0 = time.perf_counter()
    with open(os.path.join(WORK, ".out"), "w") as o, open(os.path.join(WORK, ".err"), "w") as e:
        p = subprocess.Popen(measuring(cmd), cwd=root, stdout=o, stderr=e, env=env)
        p.wait()
    wall = time.perf_counter() - t0
    out, err = open(os.path.join(WORK, ".out")).read(), open(os.path.join(WORK, ".err")).read()
    if p.returncode != 0: raise RuntimeError(f"{cmd}: {(out + err)[-1500:]}")
    instr, peak = usage_of(err)
    return {"wall": wall, "instr": instr, "peak": peak}

def signal_child(pid, sig, depth=1 if MAC else 2):
    """The command a `measuring` wrapper runs, signalled, so the wrappers report and end: the
    wrapper's child on macOS; on Linux its grandchild, with GNU time between perf and it."""
    for c in subprocess.run(["pgrep", "-P", str(pid)], capture_output=True, text=True).stdout.split():
        if depth > 1: signal_child(int(c), sig, depth - 1)
        else:
            try: os.kill(int(c), sig)
            except ProcessLookupError: pass

class Lines:
    """A process whose output (stdout and stderr together) is read as it comes, each line with the
    time it arrived, so a caller can wait for a line while doing something else."""
    def __init__(self, cmd, cwd, measured=False, env=None):
        self.t0 = time.perf_counter()
        self.measured = measured
        self.err_path = os.path.join(WORK, ".lines-err")
        self.err = open(self.err_path, "w") if measured else None
        # Measured: the wrapper's report goes to stderr, kept apart from the tool's lines (on macOS
        # /usr/bin/time writes there; the tool's own stderr is joined to its stdout by a shell).
        if measured:
            cmd = measuring(["/bin/sh", "-c", 'exec "$@" 2>&1', "sh"] + cmd)
        self.p = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=self.err if measured else subprocess.STDOUT,
                                  text=True, start_new_session=True, env=env)
        self.lines, self.cv = [], threading.Condition()
        threading.Thread(target=self._read, daemon=True).start()
    def _read(self):
        for line in self.p.stdout:
            with self.cv:
                self.lines.append((time.perf_counter(), line))
                self.cv.notify_all()
        with self.cv:
            self.lines.append((time.perf_counter(), None))
            self.cv.notify_all()
    def wait(self, pattern, after=0.0, timeout=120):
        """The first line at or after `after` matching `pattern`: (time, match), or None at timeout."""
        rx = re.compile(pattern)
        deadline = time.perf_counter() + timeout
        i = 0
        with self.cv:
            while True:
                while i < len(self.lines):
                    t, line = self.lines[i]
                    i += 1
                    if line is None: return None
                    if t >= after:
                        m = rx.search(line)
                        if m: return t, m
                left = deadline - time.perf_counter()
                if left <= 0: return None
                self.cv.wait(left)
    def said(self):
        with self.cv: return "".join(l for _, l in self.lines if l)[-2500:]
    def stop(self, sig=signal.SIGKILL, wait=10):
        """Signalled (the tool, under any wrapper), then waited for: instructions and peak bytes when
        measured."""
        if self.measured: signal_child(self.p.pid, sig)
        else:
            try: os.killpg(self.p.pid, sig)
            except (ProcessLookupError, PermissionError): pass
        try: self.p.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            try: os.killpg(self.p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError): pass
            self.p.wait()
        if not self.measured: return None, None
        self.err.close()
        return usage_of(open(self.err_path).read())

def until_has(path, marker, timeout=30):
    """Poll a file (every 0.5 ms) until it has `marker`: the time it did, or None at timeout."""
    deadline = time.perf_counter() + timeout
    while time.perf_counter() < deadline:
        try:
            with open(path, "rb") as f:
                if marker.encode() in f.read(): return time.perf_counter()
        except OSError: pass
        time.sleep(0.0005)
    return None

# ---------------------------------------------------------------- this bundler

def esb_clear(root): shutil.rmtree(os.path.join(root, "node_modules", ".cache"), ignore_errors=True)

def esb_watch_first(esb, root, entry, flags, extra):
    """A watcher up to its first build (and its save, when it saves): wall seconds from its start to
    the build, the build's own ms, the answers it computed, the process's instructions and peak."""
    w = Lines([esb, entry, "--watch", "--timing", "--watch-interval=5", "--outfile=out/out.js"] + flags + extra, root, measured=True)
    got = w.wait(BUILD.pattern, timeout=300)
    if got is None or got[1].group(1) != "1":
        w.stop()
        raise RuntimeError(f"{esb}: no first build:\n" + w.said())
    t, m = got
    if "--no-cache" not in flags: w.wait("|".join(re.escape(s) for s in SAVED), timeout=60)
    instr, peak = w.stop()
    return {"wall": t - w.t0, "ms": float(m.group(2)), "answers": int(m.group(3)), "instr": instr, "peak": peak}

def esb_watch_edits(esb, root, entry, module, original, count, extra):
    """One watcher, `count` edits one after another: each rebuild's own ms and answers, and the time
    from the edit's write until the output has it."""
    w = Lines([esb, entry, "--watch", "--timing", "--watch-interval=5", "--outfile=out/out.js"] + extra, root)
    saved = "|".join(re.escape(s) for s in SAVED)
    try:
        if w.wait(saved, timeout=300) is None: raise RuntimeError(f"{esb}: the first build never saved:\n" + w.said())
        own, e2e = [], []
        for i in range(count):
            time.sleep(0.2)
            marker = edit(root, module, original)
            t0 = time.perf_counter()
            seen = until_has(os.path.join(root, "out", "out.js"), marker)
            got = w.wait(BUILD.pattern, after=t0, timeout=60)
            if got is None or seen is None: raise RuntimeError(f"{esb}: no rebuild after edit {i + 1}:\n" + w.said())
            e2e.append({"ms": (seen - t0) * 1000})
            own.append({"ms": float(got[1].group(2)), "answers": int(got[1].group(3))})
            if w.wait(saved, after=got[0], timeout=60) is None: raise RuntimeError(f"{esb}: rebuild {i + 1} never saved:\n" + w.said())
        return own, e2e
    finally:
        w.stop()

def bench_esb(r, name, esb, extra, root, entry, module, original):
    once = lambda flags: timed([esb, entry, "--outfile=out/out.js"] + flags + extra, root)
    esb_clear(root)
    r["one-shot"][name] = [once([]) for _ in range(runs)]
    r["one-shot --minify"][name] = [once(["--minify"]) for _ in range(runs)]
    cold = []
    for _ in range(runs):
        esb_clear(root)
        cold.append(once(["--cache"]))
    r["cache: cold"][name] = cold
    r["cache: warm, unchanged"][name] = [once(["--cache"]) for _ in range(runs)]
    warm_edit = []
    for _ in range(runs):
        edit(root, module, original)
        warm_edit.append(once(["--cache"]))
    r["cache: warm, one edit"][name] = warm_edit
    write(root, module, original)
    r["watch: first build"][name] = [esb_watch_first(esb, root, entry, ["--no-cache"], extra) for _ in range(runs)]
    once(["--cache"])  # the cache up to date with the files
    r["watch: first build, warm cache"][name] = [esb_watch_first(esb, root, entry, [], extra) for _ in range(runs)]
    own, e2e = esb_watch_edits(esb, root, entry, module, original, runs, extra)
    r["watch: rebuild, own time"][name] = own
    r["watch: rebuild, edit → output"][name] = e2e
    return "done"

# ---------------------------------------------------------------- tools driven by a node script

def node_watch_first(cmd, root):
    """A node script's watcher up to its first build (it prints FIRST), then until it ends (no edits):
    wall seconds from its start to FIRST, the first build as the script timed it, instructions, peak."""
    w = Lines(cmd, root, measured=True)
    got = w.wait(r"^FIRST$", timeout=300)
    if got is None:
        w.stop()
        raise RuntimeError(f"{cmd[1]}: no first build:\n" + w.said())
    done = w.wait(r"^\{", timeout=120)
    w.p.wait(timeout=60)
    instr, peak = w.stop()
    if done is None: raise RuntimeError(f"{cmd[1]}: no result:\n" + w.said())
    line = next(l for _, l in reversed(w.lines) if l and l.startswith("{"))
    return {"wall": got[0] - w.t0, "ms": json.loads(line)["first"], "instr": instr, "peak": peak}

def node_json(cmd, what):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0: raise RuntimeError(f"{what}: {(p.stdout + p.stderr)[-1500:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])

# ---------------------------------------------------------------- esbuild

def bench_esbuild(r, name, pkg, extra, root, entry, module, original):
    cli = os.path.join(pkg, "bin", "esbuild")
    script = os.path.join(REPO, "tools", "bench-esbuild.mjs")
    once = lambda flags: timed([cli, entry, "--bundle", "--outfile=out/esbuild.js", "--log-level=warning"] + flags, root)
    r["one-shot"][name] = [once([]) for _ in range(runs)]
    r["one-shot --minify"][name] = [once(["--minify"]) for _ in range(runs)]
    r["watch: first build"][name] = [node_watch_first(["node", script, pkg, root, entry, module, "0"], root) for _ in range(runs)]
    got = node_json(["node", script, pkg, root, entry, module, str(runs)], "esbuild's context")
    r["watch: rebuild, own time"][name] = [{"ms": ms} for ms in got["rebuilds"]]
    got = node_json(["node", script, pkg, root, entry, module, str(runs), "--watch"], "esbuild's watch")
    r["watch: rebuild, edit → output"][name] = [{"ms": ms} for ms in got["rebuilds"]]
    return "done"

# ---------------------------------------------------------------- Turbopack

TP_CACHE, TP_DEV_CACHE = ".bench-tp-cache", ".bench-tp-dev-cache"
# dev colours "event" whatever the terminal: the colour codes are part of the word.
TP_EVENT = r"event\S* - .*?(\d+(?:\.\d+)?)(ms|s) \(\d+ tasks"

def tp_clear(root):
    for d in (TP_CACHE, TP_DEV_CACHE, "dist", ".turbopack"):
        shutil.rmtree(os.path.join(root, d), ignore_errors=True)

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    return port

def fetch(url):
    req = urllib.request.Request(url, headers={"Accept-Encoding": "gzip"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        body = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip": body = gzip.decompress(body)
        return body.decode("utf-8", "replace")

def chunks_of(port):
    return re.findall(r'src="([^"]+)"', fetch(f"http://127.0.0.1:{port}/"))

def tp_dev(tp, root, entry, flags, measured):
    port = free_port()
    w = Lines([tp, "dev", entry, "--eager-compile", "--no-open", "--log-detail", "-p", str(port), "-H", "127.0.0.1"] + flags,
              root, measured=measured)
    return w, port

def tp_ready(port, deadline):
    """Once the page and every chunk it names are served: what each chunk says."""
    while time.time() < deadline:
        try:
            texts = {c: fetch(f"http://127.0.0.1:{port}{c}") for c in chunks_of(port)}
            if texts and all(len(t) > 0 for t in texts.values()): return texts
        except Exception:
            time.sleep(0.005)
    raise RuntimeError("turbopack dev never served its chunks")

def tp_dev_first(tp, root, entry, flags):
    """dev from its start until its page's chunks are served. With a persistent cache, stopped by
    SIGINT (its exit handler saves the cache) and waited for; otherwise killed."""
    w, port = tp_dev(tp, root, entry, flags, measured=True)
    try:
        tp_ready(port, time.time() + 300)
    except Exception:
        w.stop()
        raise
    wall = time.perf_counter() - w.t0
    instr, peak = w.stop(signal.SIGINT if "--persistent-caching" in flags else signal.SIGKILL, wait=120)
    return {"wall": wall, "instr": instr, "peak": peak}

def tp_dev_edits(tp, root, entry, module, original, count):
    """One dev server, `count` edits: for each, the time from the edit's write until the chunk it
    serves has the edit (none when it never does: a package that says it has no side effects lets
    Turbopack skip a module the edit is in), with what dev's event line said the update took."""
    w, port = tp_dev(tp, root, entry, [], measured=False)
    try:
        tp_ready(port, time.time() + 300)
        e2e, where = [], None
        for i in range(count):
            time.sleep(0.5)
            marker = edit(root, module, original)
            t0 = time.perf_counter()
            deadline, seen = t0 + 10, None
            while seen is None and time.perf_counter() < deadline:
                try:
                    # Once it is known which chunk holds the module, only that one is asked for.
                    if where is not None:
                        if marker in fetch(f"http://127.0.0.1:{port}{where}"): seen = time.perf_counter()
                    else:
                        hit = [c for c in chunks_of(port) if marker in fetch(f"http://127.0.0.1:{port}{c}")]
                        if hit: where, seen = hit[0], time.perf_counter()
                except Exception:
                    pass
            got = w.wait(TP_EVENT, after=t0, timeout=10)
            if got is None: raise RuntimeError(f"turbopack dev said nothing of edit {i + 1}:\n" + w.said())
            v, unit = float(got[1].group(1)), got[1].group(2)
            # What its event says, kept beside the measurement and never shown as the rebuild's time
            # (see `bench_turbopack`).
            if seen is not None: e2e.append({"ms": (seen - t0) * 1000, "event": v * 1000 if unit == "s" else v})
        return e2e
    finally:
        w.stop()

def tp_wrote(root, marker, timeout):
    """Poll dist (every 0.5 ms) until a chunk has `marker` and the runtime's chunk is there: the time
    it was so, or None at timeout. Chunks are named by what they say, so an edit's is a new file."""
    dist, read = os.path.join(root, "dist"), set()
    deadline = time.perf_counter() + timeout
    has = runtime = False
    while time.perf_counter() < deadline:
        try: names = [f for f in os.listdir(dist) if f.endswith(".js")]
        except OSError: names = []
        for f in names:
            try:
                path = os.path.join(dist, f)
                st = os.stat(path)
                key = (f, st.st_ino, st.st_size, st.st_mtime_ns)
                if key in read or st.st_size == 0: continue
                with open(path, "rb") as h: text = h.read()
            except OSError: continue
            read.add(key)
            if f.startswith("turbopack-"): runtime = True
            if marker.encode() in text: has = True
        if has and runtime: return time.perf_counter()
        time.sleep(0.0005)
    return None

def bench_turbopack_build_watch(r, name, tp, root, entry, module, original):
    """`build --watch` (Next.js 16.5's CLI and later), which writes its output to disk as the other
    tools' watchers do. It says nothing when a build is done, so each is timed until the output has
    the module's marker. Its other rows are `build`'s, so only the watch rows are run."""
    base = [tp, "build", entry, "--target", "browser", "--no-sourcemap", "--no-minify"]
    cached = ["--persistent-caching", "--cache-dir", TP_CACHE]
    def first(flags, marker):
        shutil.rmtree(os.path.join(root, "dist"), ignore_errors=True)
        w = Lines(base + ["--watch"] + flags, root, measured=True)
        seen = tp_wrote(root, marker, 300)
        instr, peak = w.stop(signal.SIGINT if flags else signal.SIGKILL, wait=120)
        if seen is None: raise RuntimeError("turbopack build --watch never wrote its output:\n" + w.said())
        return {"wall": seen - w.t0, "instr": instr, "peak": peak}
    tp_clear(root)
    marker = edit(root, module, original)
    r["watch: first build"][name] = [first([], marker) for _ in range(runs)]
    first(cached, marker)  # the cache up to date with the files
    r["watch: first build, warm cache"][name] = [first(cached, marker) for _ in range(runs)]
    shutil.rmtree(os.path.join(root, "dist"), ignore_errors=True)
    w = Lines(base + ["--watch"], root)
    try:
        if tp_wrote(root, marker, 300) is None: raise RuntimeError("turbopack build --watch never wrote its output:\n" + w.said())
        e2e = r["watch: rebuild, edit → output"][name] = []
        for i in range(runs):
            time.sleep(0.5)
            marker = edit(root, module, original)
            t0 = time.perf_counter()
            seen = tp_wrote(root, marker, 60)
            if seen is None: raise RuntimeError(f"turbopack build --watch never wrote edit {i + 1}:\n" + w.said())
            e2e.append({"ms": (seen - t0) * 1000})
    finally:
        w.stop()
    return "done"

def bench_turbopack(r, name, tp, extra, root, entry, module, original):
    if "build-watch" in extra: return bench_turbopack_build_watch(r, name, tp, root, entry, module, original)
    base = [tp, "build", entry, "--target", "browser", "--no-sourcemap"]
    plain = base + ["--no-minify"]
    cached = plain + ["--persistent-caching", "--cache-dir", TP_CACHE]
    def once(cmd):
        shutil.rmtree(os.path.join(root, "dist"), ignore_errors=True)
        return timed(cmd, root)
    tp_clear(root)
    r["one-shot"][name] = [once(plain) for _ in range(runs)]
    r["one-shot --minify"][name] = [once(base) for _ in range(runs)]
    cold = []
    for _ in range(runs):
        shutil.rmtree(os.path.join(root, TP_CACHE), ignore_errors=True)
        cold.append(once(cached))
    r["cache: cold"][name] = cold
    r["cache: warm, unchanged"][name] = [once(cached) for _ in range(runs)]
    warm_edit = []
    for _ in range(runs):
        marker = edit(root, module, original)
        warm_edit.append(once(cached))
        if not any(marker in open(os.path.join(root, "dist", f)).read() for f in os.listdir(os.path.join(root, "dist")) if f.endswith(".js")):
            warm_edit[-1]["missing"] = True
    r["cache: warm, one edit"][name] = warm_edit
    write(root, module, original)
    r["watch: first build"][name] = [tp_dev_first(tp, root, entry, []) for _ in range(runs)]
    dev_cached = ["--persistent-caching", "--cache-dir", TP_DEV_CACHE]
    tp_dev_first(tp, root, entry, dev_cached)  # the cache up to date with the files
    r["watch: first build, warm cache"][name] = [tp_dev_first(tp, root, entry, dev_cached) for _ in range(runs)]
    # No own time: what Turbopack dev's event says an update took leaves out the work it does for a
    # chunk when the chunk is asked for, after the event (three: 7.6 ms said, 149 ms until the edit
    # is served). Its rebuild is the edit → output measurement, taken as every tool's is.
    e2e = r["watch: rebuild, edit → output"][name] = tp_dev_edits(tp, root, entry, module, original, runs)
    missing = sum(1 for s in warm_edit if s.get("missing"))
    notes = []
    if missing: notes.append(f"{missing} of {runs} warm-cache builds left the edit out")
    if len(e2e) < runs: notes.append(f"dev never served {runs - len(e2e)} of {runs} edits (the package says it has no side effects)")
    return "done" + ("; " + "; ".join(notes) if notes else "")

# ---------------------------------------------------------------- Vite and Rolldown

def bench_rollup_family(r, name, pkg, script, root, entry, module, original):
    once = lambda flags: timed(["node", script, pkg, root, entry, module, "once", "0"] + flags, root)
    r["one-shot"][name] = [once([]) for _ in range(runs)]
    r["one-shot --minify"][name] = [once(["--minify"]) for _ in range(runs)]
    r["watch: first build"][name] = [node_watch_first(["node", script, pkg, root, entry, module, "watch", "0"], root) for _ in range(runs)]
    got = node_json(["node", script, pkg, root, entry, module, "watch", str(runs)], f"{name}'s watch")
    r["watch: rebuild, own time"][name] = [{"ms": ms} for ms in got["own"]]
    r["watch: rebuild, edit → output"][name] = [{"ms": ms} for ms in got["rebuilds"]]
    return "done" if not got["missing"] else f"done; {got['missing']} of {runs} rebuilds left the edit out (the package says it has no side effects)"

def bench_vite(r, name, pkg, extra, root, entry, module, original):
    return bench_rollup_family(r, name, pkg, os.path.join(REPO, "tools", "bench-vite.mjs"), root, entry, module, original)

def bench_rolldown(r, name, pkg, extra, root, entry, module, original):
    return bench_rollup_family(r, name, pkg, os.path.join(REPO, "tools", "bench-rolldown.mjs"), root, entry, module, original)

# ---------------------------------------------------------------- webpack and Rspack

def bench_pack(kind):
    def bench(r, name, pkg, extra, root, entry, module, original):
        script = os.path.join(REPO, "tools", "bench-pack.mjs")
        cache = os.path.join(root, f".bench-{kind}-cache")
        cmd = lambda mode, n, flags: ["node", script, kind, pkg, root, entry, module, mode, str(n)] + flags
        once = lambda flags: timed(cmd("once", 0, flags), root)
        shutil.rmtree(cache, ignore_errors=True)
        r["one-shot"][name] = [once([]) for _ in range(runs)]
        r["one-shot --minify"][name] = [once(["--minify"]) for _ in range(runs)]
        cold = []
        for _ in range(runs):
            shutil.rmtree(cache, ignore_errors=True)
            cold.append(once([f"--cache={cache}"]))
        r["cache: cold"][name] = cold
        r["cache: warm, unchanged"][name] = [once([f"--cache={cache}"]) for _ in range(runs)]
        warm_edit = []
        for _ in range(runs):
            edit(root, module, original)
            warm_edit.append(once([f"--cache={cache}"]))
        r["cache: warm, one edit"][name] = warm_edit
        write(root, module, original)
        r["watch: first build"][name] = [node_watch_first(cmd("watch", 0, []), root) for _ in range(runs)]
        once([f"--cache={cache}"])  # the cache up to date with the files
        r["watch: first build, warm cache"][name] = [node_watch_first(cmd("watch", 0, [f"--cache={cache}"]), root) for _ in range(runs)]
        got = node_json(cmd("watch", runs, []), f"{kind}'s watch")
        r["watch: rebuild, own time"][name] = [{"ms": ms} for ms in got["own"]]
        r["watch: rebuild, edit → output"][name] = [{"ms": ms} for ms in got["rebuilds"]]
        return "done" if not got["missing"] else f"done; {got['missing']} of {runs} rebuilds left the edit out"
    return bench

# ---------------------------------------------------------------- Bun

BUN_BUNDLED = r"Bundled \d+ modules? in ([\d.]+)ms"

def bench_bun(r, name, bun, extra, root, entry, module, original):
    out = os.path.join("out", "bun.js")
    base = [bun, "build", entry, "--outfile", out, "--target", "browser"]
    once = lambda flags: timed(base + flags, root)
    r["one-shot"][name] = [once([]) for _ in range(runs)]
    r["one-shot --minify"][name] = [once(["--minify"]) for _ in range(runs)]
    firsts = []
    for _ in range(runs):
        os.path.exists(os.path.join(root, out)) and os.remove(os.path.join(root, out))
        w = Lines(base + ["--watch", "--no-clear-screen"], root, measured=True)
        got = w.wait(BUN_BUNDLED, timeout=120)
        instr, peak = w.stop()
        if got is None: raise RuntimeError("bun build --watch: no first build:\n" + w.said())
        firsts.append({"wall": got[0] - w.t0, "ms": float(got[1].group(1)), "instr": instr, "peak": peak})
    r["watch: first build"][name] = firsts
    w = Lines(base + ["--watch", "--no-clear-screen"], root)
    try:
        if w.wait(BUN_BUNDLED, timeout=120) is None: raise RuntimeError("bun build --watch: no first build:\n" + w.said())
        own, e2e = [], []
        for i in range(runs):
            time.sleep(0.3)
            # On Linux bun's watcher watches a file under node_modules by itself, not its directory,
            # and misses one replaced by a rename (on macOS it sees both): its edits are written in
            # place, as an editor that saves in place writes them.
            marker = edit(root, module, original, in_place=True)
            t0 = time.perf_counter()
            seen = until_has(os.path.join(root, out), marker, timeout=10)
            got = w.wait(BUN_BUNDLED, after=t0, timeout=1)
            if got is None or seen is None: raise RuntimeError(f"bun build --watch: no rebuild after edit {i + 1}:\n" + w.said())
            e2e.append({"ms": (seen - t0) * 1000})
            own.append({"ms": float(got[1].group(1))})
        r["watch: rebuild, own time"][name] = own
        r["watch: rebuild, edit → output"][name] = e2e
    finally:
        w.stop()
    return "done"

# ---------------------------------------------------------------- the runs and the tables

SCENARIOS = ["one-shot", "one-shot --minify", "cache: cold", "cache: warm, unchanged", "cache: warm, one edit",
             "watch: first build", "watch: first build, warm cache", "watch: rebuild, own time", "watch: rebuild, edit → output"]
BENCH = {"esb": bench_esb, "esbuild": bench_esbuild, "turbopack": bench_turbopack, "vite": bench_vite,
         "rolldown": bench_rolldown, "webpack": bench_pack("webpack"), "rspack": bench_pack("rspack"), "bun": bench_bun}

results, notes = {}, {}  # app -> scenario -> tool -> [samples]; app -> tool -> what happened
os.makedirs(WORK, exist_ok=True)
loads = []
if saved:
    apps = []
    for path in saved:
        got = json.load(open(path))
        for app in got["results"]:
            if app not in apps: apps.append(app)
            for s, by_tool in got["results"][app].items(): results.setdefault(app, {}).setdefault(s, {}).update(by_tool)
            notes.setdefault(app, {}).update(got["notes"][app])
        loads.append(got.get("load", "?"))
for app in ([] if saved else apps):
    root, entry, module = prepare(app)
    original = open(os.path.join(root, module)).read()
    edit_offset = edit_at(app, original)
    os.environ["BENCH_EDIT_AT"] = str(edit_offset)
    print(f"== {app}: {entry}, editing {module}", flush=True)
    results[app] = {s: {} for s in SCENARIOS}
    notes[app] = {}
    for name, kind, path, extra in tools:
        write(root, module, original)
        try:
            said = BENCH[kind](results[app], name, path, extra, root, entry, module, original)
        except Exception as e:
            import traceback; said = f"FAILED: {str(e)[:400]}\n" + "".join(traceback.format_exception(e)[-4:])
        write(root, module, original)
        notes[app][name] = said
        print(f"  {name}: {said}", flush=True)
        with open(os.path.join(WORK, "results.json"), "w") as f: json.dump({"results": results, "notes": notes}, f, indent=1)

def med(xs): return statistics.median(xs)

def cell(samples):
    if not samples: return "–"
    s0 = samples[0]
    parts = []
    if "wall" in s0:
        walls = [s["wall"] * 1000 for s in samples]
        if "ms" in s0: parts.append(f"{med([s['ms'] for s in samples]):.0f} ms build")
        parts.append(f"{med(walls):.0f} ms ({min(walls):.0f}–{max(walls):.0f})")
    else:
        ms = [s["ms"] for s in samples]
        parts.append(f"{med(ms):.1f} ms ({min(ms):.1f}–{max(ms):.1f})")
    if s0.get("instr") is not None: parts.append(f"{med([s['instr'] for s in samples]) / 1e9:.2f} G")
    if s0.get("peak") is not None: parts.append(f"{med([s['peak'] for s in samples]) / 2**20:.0f} MB")
    if "answers" in s0: parts.append(f"{med([s['answers'] for s in samples]):.0f} answers")
    missing = sum(1 for s in samples if s.get("missing"))
    if missing: parts.append(f"edit missing in {missing}")
    return " · ".join(parts)

load = (subprocess.run(["sysctl", "-n", "vm.loadavg"], capture_output=True, text=True).stdout.strip() if MAC
        else " ".join(open("/proc/loadavg").read().split(" ")[:3]))
if saved: load = "; ".join(str(l) for l in loads)
runs = max((len(v) for a in results.values() for s in a.values() for v in s.values()), default=runs)
lines = [f"# Build times, {time.strftime('%Y-%m-%d %H:%M')}", "",
         f"Median of {runs} runs; least–most in brackets. G: instructions retired, all threads. "
         f"MB: peak memory. Load average at the end: {load}.", ""]
for name, kind, path, extra in tools: lines.append(f"- **{name}** ({kind}): `{path}` {' '.join(extra)}")
for app in apps:
    lines += ["", f"## {app}", "", "| | " + " | ".join(n for n, _, _, _ in tools) + " |", "|---" * (len(tools) + 1) + "|"]
    for s in SCENARIOS:
        lines.append(f"| {s} | " + " | ".join(cell(results[app][s].get(n, [])) for n, _, _, _ in tools) + " |")
    odd = [f"- {n}: {notes[app][n]}" for n, _, _, _ in tools if notes[app].get(n, "done") != "done"]
    if odd: lines += [""] + odd
# Runs saved before Turbopack's event was left out have it as an own time: not shown.
for _app in results:
    for _n, _k, _, _ in tools:
        if _k == "turbopack": results[_app].get("watch: rebuild, own time", {}).pop(_n, None)

def headline(samples):
    """The one number a summary shows: wall time for a fresh process or a watcher's first build
    (from its start), the rebuild's ms otherwise."""
    if not samples: return None
    return med([s["wall"] * 1000 if "wall" in s else s["ms"] for s in samples])

# What each row is measured against: esbuild's own build of that kind. esbuild has no persistent
# cache, so a cached run is against the fresh process esbuild runs instead, and a watcher's first
# build from a warm cache against esbuild's watcher's first build. Both rebuild rows are against
# esbuild's rebuild() (its own time), so the edit → output row shows what noticing and writing add,
# esbuild's polling watcher included.
BASELINE = {"one-shot": "one-shot", "one-shot --minify": "one-shot --minify",
            "cache: cold": "one-shot", "cache: warm, unchanged": "one-shot", "cache: warm, one edit": "one-shot",
            "watch: first build": "watch: first build", "watch: first build, warm cache": "watch: first build",
            "watch: rebuild, own time": "watch: rebuild, own time", "watch: rebuild, edit → output": "watch: rebuild, own time"}

def ms(v): return "–" if v is None else f"{v:.0f}" if v >= 10 else f"{v:.1f}"

def times(r):
    """A multiple of the baseline, to two significant figures."""
    return f"{r:.2f}×" if r < 1 else f"{r:.1f}×" if r < 10 else f"{r:.0f}×"

base_tool = next((n for n, k, _, _ in tools if k == "esbuild"), None)
if base_tool is None:
    summary = ["", "## Summary", "", "Medians in ms; fastest in bold; – where the tool has no such mode.", ""]
    for app in apps:
        summary += [f"### {app}", "", "| | " + " | ".join(n for n, _, _, _ in tools) + " |", "|---" * (len(tools) + 1) + "|"]
        for s in SCENARIOS:
            vals = [headline(results[app][s].get(n, [])) for n, _, _, _ in tools]
            best = min((v for v in vals if v is not None), default=None)
            summary.append(f"| {s} | " + " | ".join(f"**{ms(v)}**" if v == best and v is not None else ms(v) for v in vals) + " |")
        summary.append("")
else:
    others = [n for n, _, _, _ in tools if n != base_tool]
    summary = ["", "## Summary", "",
               f"Each tool's median time as a multiple of {base_tool}'s (lower is faster); the first column is "
               f"{base_tool}'s, in ms. A row is against {base_tool}'s build of the same kind; {base_tool} has no "
               f"persistent cache, so the cache rows are against its one-shot and the warm watcher's first build "
               f"against its watcher's first build. Both rebuild rows are against its `rebuild()`, so its own "
               f"edit → output shows what its polling watcher adds. Fastest in bold; – where the tool has no such mode.", ""]
    for app in apps:
        summary += [f"### {app}", "", f"| | {base_tool} (ms) | " + " | ".join(others) + " |", "|---" * (len(others) + 2) + "|"]
        for s in SCENARIOS:
            base = headline(results[app][BASELINE[s]].get(base_tool, []))
            own = headline(results[app][s].get(base_tool, []))
            vals = {n: headline(results[app][s].get(n, [])) for n in [base_tool] + others}
            best = min((v for v in vals.values() if v is not None), default=None)
            def rel(n):
                v = vals[n]
                if v is None or not base: return "–"
                t = times(v / base)
                return f"**{t}**" if v == best else t
            first = "–" if base is None else ms(base)
            if s != BASELINE[s] and own is not None: first = f"{first} ({times(own / base)})"
            if s == BASELINE[s] and own == best and own is not None: first = f"**{first}**"
            summary.append(f"| {s} | {first} | " + " | ".join(rel(n) for n in others) + " |")
        summary.append("")
# Ours against Turbopack: every app in one table, ours as a multiple of Turbopack's time, our
# faster plan in each cell (marked when it is not the first esb tool named).
ours_tools = [n for n, k, _, _ in tools if k == "esb"]
tp_tools = [n for n, k, _, _ in tools if k == "turbopack"]
tp_tool = tp_tools[0] if tp_tools else None
if tp_tool and ours_tools:
    plans = " or ".join(ours_tools)
    summary += [f"## Ours against {tp_tool}", "",
                f"Our time as a multiple of {tp_tool}'s: below 1× ours is faster. Each cell is the faster of {plans}"
                + (f"; † where that is {', '.join(ours_tools[1:])}" if len(ours_tools) > 1 else "")
                + (f", against the faster of {' or '.join(tp_tools)}; ‡ where that is {', '.join(tp_tools[1:])}" if len(tp_tools) > 1 else "") + ". "
                f"– where {tp_tool} has no such mode or never shows the edit.", "",
                "| | " + " | ".join(apps) + " |", "|---" * (len(apps) + 1) + "|"]
    for s in SCENARIOS:
        if all(not results[app][s].get(t) for app in apps for t in tp_tools): continue
        row = []
        for app in apps:
            tp, tp_by = min(((v, t) for t in tp_tools if (v := headline(results[app][s].get(t, []))) is not None), default=(None, None))
            got = [(headline(results[app][s].get(n, [])), n) for n in ours_tools]
            got = [(v, n) for v, n in got if v is not None]
            if tp is None or not got: row.append("–"); continue
            v, n = min(got)
            row.append(times(v / tp) + ("†" if n != ours_tools[0] else "") + ("‡" if tp_by != tp_tool else ""))
        summary.append(f"| {s} | " + " | ".join(row) + " |")
    summary.append("")
lines[4 + len(tools):4 + len(tools)] = summary
text = "\n".join(lines) + "\n"
print(text)
if not saved:
    with open(os.path.join(WORK, "results.json"), "w") as f: json.dump({"results": results, "notes": notes, "load": load}, f, indent=1)
if out_md:
    with open(out_md, "w") as f: f.write(text)
