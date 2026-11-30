# Head to head: every way a build runs, eight bundlers

Ours beside esbuild, Turbopack, Vite 8, Rolldown, Rspack, webpack and Bun, in each way a build
runs: a fresh process with no cache, a fresh process with a persistent cache (cold, warm, warm
after one edit), and a long-running watcher (its first build with and without a cache, and its
rebuild after one edit). A tool with no such mode shows –. `results.md` is the full table (least and
most beside each median, instructions, peak memory, our answers computed). `results.json` has every
sample.

Measured 2026-11-29 on Linux (`computer.jimmyhmiller.com`: AMD Ryzen AI Max+ 395, 16 cores / 32
threads, Linux 7.0, Node 22.21). Median of 7 runs. Load average at the end was 3–7, from other
users' jobs. The Mac was at load 110–130 that day, which makes wall times there meaningless.

- **ours**: `esb` built `-O3` from 8ac9ad3 (Coil 32c95335, built on that host), every run with
  `--pipeline=full` (stages run in parallel); default strategy (`once` for one-shot, `incremental`
  for `--cache` and `--watch`).
- **ours-serial**: the same binary with the default plan, `--pipeline=single`.
- esbuild 0.28.2, Vite 8.3.8 (Rolldown underneath), Rolldown 1.3.1 on its own, Rspack 2.3.2,
  webpack 5.112.2, Bun 1.4.2.
- Turbopack: `turbopack-cli` from next.js 4ebb2b7a5b with `benchmarks/bundlers/turbopack-cli-cache.patch`,
  which makes its persistent cache work as Next.js's does (see below).

Reproduce: `npm ci --prefix tests && npm ci --prefix benchmarks/bundlers`, build `esb` at `-O3`,
build the patched `turbopack-cli`, then

```sh
B=benchmarks/bundlers/node_modules
python3 tools/bench.py --runs=7 --apps=zod,three,datefns,rx,manyzod,large --out=results.md \
  ours=esb:out/bin-o3/esb:--pipeline=full ours-serial=esb:out/bin-o3/esb \
  esbuild=esbuild:tests/node_modules/esbuild \
  turbopack=turbopack:PATH/turbopack-cli vite=vite:$B/vite rolldown=rolldown:$B/rolldown \
  rspack=rspack:$B/@rspack/core webpack=webpack:$B/webpack bun=bun:$(which bun)
```

`tools/bench.py --from=results.json NAME=KIND:PATH…` renders saved runs again.

## The apps

| app | what | the edit |
|---|---|---|
| zod | `tests/apps/zod.js`, 96 modules | a statement added at the top of a module in the middle of the bundle, in `node_modules` |
| three | `tests/apps/three.js` | the same, in `three.module.js` (a package that says it has no side effects) |
| datefns | `tests/apps/datefns.js` | the same |
| rx | `tests/apps/rx.js`, 225 modules | the same |
| manyzod | twelve copies of zod, one entry | the same, in one copy |
| large | 10,000 generated modules over 128 shared ones, 32 reports between them and the entry | the same, to one of the app's own modules |

## Summary

Each tool's median time as a multiple of esbuild's: below 1× is faster than esbuild, above is
slower. The first column is esbuild's own time in ms, the baseline for that row.

- One-shot and watch rows are against esbuild's build of the same kind.
- esbuild has no persistent cache, so the cache rows are against its one-shot (what you run with
  esbuild instead), and a watcher's first build from a warm cache against esbuild's watcher's first
  build.
- Both rebuild rows are against esbuild's `rebuild()`. "Own time" is as the tool reports it;
  "edit → output" is from the edit's write until the output on disk has it (Turbopack dev: until it
  serves it). esbuild's own edit → output is in brackets in the first column: what its polling
  watcher adds.
- Bold is the fastest of the tools that have that mode. – where a tool has no such mode.

Times are wall time from the process's start for fresh processes and first builds. The milliseconds
behind every cell are in `results.md`.

### zod

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 30 | 1.7× | 2.8× | 5.1× | 4.9× | 2.7× | 3.5× | 14× | **0.81×** |
| one-shot --minify | 30 | 1.9× | 2.9× | 5.7× | 4.7× | 2.9× | 4.9× | 32× | **0.79×** |
| cache: cold | 30 | **2.4×** | 3.5× | 5.4× | – | – | 4.0× | 21× | – |
| cache: warm, unchanged | 30 | **1.2×** | 1.4× | 1.2× | – | – | 3.2× | 9.7× | – |
| cache: warm, one edit | 30 | **1.4×** | 1.6× | 3.6× | – | – | 3.3× | 13× | – |
| watch: first build | 69 | 0.80× | 1.2× | 2.0× | 2.0× | 1.1× | 1.4× | 6.3× | **0.38×** |
| watch: first build, warm cache | 69 | **0.45×** | 0.48× | 0.69× | – | – | 1.5× | 4.1× | – |
| watch: rebuild, own time | 17 | 0.59× | **0.24×** | 0.72× | 1.2× | 0.60× | 1.3× | 6.1× | – |
| watch: rebuild, edit → output | 17 (7.3×) | 0.63× | **0.30×** | 1.1× | 1.5× | 0.84× | 1.6× | 6.3× | – |

### three

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 102 | 1.1× | 1.3× | 4.0× | 2.0× | 0.93× | 1.3× | 4.4× | **0.47×** |
| one-shot --minify | 109 | 1.2× | 1.6× | 5.2× | 1.9× | 0.86× | 1.9× | 12× | **0.48×** |
| cache: cold | 102 | 1.3× | 1.3× | 4.8× | – | – | **1.2×** | 5.8× | – |
| cache: warm, unchanged | 102 | **0.36×** | 0.41× | 0.74× | – | – | 0.94× | 2.5× | – |
| cache: warm, one edit | 102 | 0.64× | 0.81× | **0.56×** | – | – | 1.1× | 3.5× | – |
| watch: first build | 142 | 0.97× | 0.78× | 3.1× | 1.2× | 0.65× | 0.75× | 3.1× | **0.33×** |
| watch: first build, warm cache | 142 | **0.23×** | 0.26× | 0.56× | – | – | 0.71× | 1.7× | – |
| watch: rebuild, own time | 92 | 0.62× | 0.21× | **0.07×** | 0.69× | 0.43× | 0.50× | 1.4× | – |
| watch: rebuild, edit → output | 92 (2.0×) | 0.64× | **0.24×** | – | 0.74× | 0.49× | 0.54× | 1.4× | – |

### datefns

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 32 | 1.2× | 1.9× | 2.7× | 5.3× | 2.3× | 3.5× | 11× | **0.75×** |
| one-shot --minify | 33 | 1.7× | 1.9× | 3.1× | 4.3× | 2.3× | 3.6× | 19× | **0.70×** |
| cache: cold | 32 | **2.7×** | 3.0× | 3.5× | – | – | 4.0× | 17× | – |
| cache: warm, unchanged | 32 | **1.2×** | 1.4× | 1.4× | – | – | 4.4× | 9.0× | – |
| cache: warm, one edit | 32 | **1.5×** | 1.9× | 2.2× | – | – | 4.6× | 11× | – |
| watch: first build | 72 | 0.94× | 1.2× | 1.3× | 2.0× | 0.99× | 1.5× | 4.9× | **0.38×** |
| watch: first build, warm cache | 72 | **0.45×** | 0.48× | 0.64× | – | – | 1.5× | 3.8× | – |
| watch: rebuild, own time | 17 | 0.98× | 0.50× | **0.48×** | 0.84× | 0.54× | 1.9× | 4.2× | – |
| watch: rebuild, edit → output | 17 (1.3×) | 1.0× | **0.53×** | 0.86× | 1.0× | 0.75× | 2.1× | 4.5× | – |

### rx

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 29 | 1.2× | 1.9× | 2.9× | 5.7× | 2.5× | 3.0× | 10× | **0.71×** |
| one-shot --minify | 30 | 1.4× | 2.0× | 3.4× | 4.9× | 2.5× | 3.3× | 17× | **0.64×** |
| cache: cold | 29 | **2.7×** | 2.8× | 3.7× | – | – | 3.4× | 15× | – |
| cache: warm, unchanged | 29 | 1.3× | **1.2×** | 1.4× | – | – | 3.1× | 9.0× | – |
| cache: warm, one edit | 29 | **1.5×** | 1.7× | 2.6× | – | – | 3.3× | 11× | – |
| watch: first build | 60 | 1.0× | 1.2× | 1.5× | 2.3× | 1.2× | 1.3× | 4.9× | **0.38×** |
| watch: first build, warm cache | 60 | 0.55× | **0.54×** | 0.78× | – | – | 1.3× | 4.2× | – |
| watch: rebuild, own time | 11 | 1.3× | **0.53×** | 0.69× | 1.1× | 0.71× | 1.2× | 3.9× | – |
| watch: rebuild, edit → output | 11 (10×) | 1.3× | **0.59×** | 1.3× | 1.4× | 1.0× | 1.4× | 4.3× | – |

### manyzod (twelve copies of zod)

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 115 | 1.4× | 5.2× | 8.4× | 2.3× | 0.98× | 1.5× | 13× | **0.61×** |
| one-shot --minify | 103 | 2.1× | 6.8× | 17× | 2.2× | 1.5× | 4.6× | 60× | **0.54×** |
| cache: cold | 115 | 3.5× | 6.7× | 10× | – | – | **1.6×** | 16× | – |
| cache: warm, unchanged | 115 | 0.89× | 1.0× | **0.56×** | – | – | 1.3× | 6.0× | – |
| cache: warm, one edit | 115 | 1.6× | 1.7× | 7.7× | – | – | **1.5×** | 9.4× | – |
| watch: first build | 141 | 2.5× | 5.1× | 5.6× | 1.5× | 0.83× | 1.1× | 21× | **0.45×** |
| watch: first build, warm cache | 141 | **0.57×** | 0.64× | 1.6× | – | – | 0.97× | 8.9× | – |
| watch: rebuild, own time | 81 | 0.63× | 0.41× | **0.21×** | 1.1× | 0.54× | 1.4× | 16× | – |
| watch: rebuild, edit → output | 81 (2.5×) | 0.66× | 0.43× | **0.31×** | 1.2× | 0.59× | 1.4× | 16× | – |

### large (10,000 modules)

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 333 | 1.2× | 2.5× | 11× | 1.1× | 0.72× | 1.5× | 8.9× | **0.59×** |
| one-shot --minify | 308 | 1.8× | 3.3× | 26× | 1.1× | 0.92× | 18× | 21× | **0.62×** |
| cache: cold | 333 | 6.1× | 6.7× | 11× | – | – | **1.7×** | 14× | – |
| cache: warm, unchanged | 333 | 1.3× | 1.3× | **0.30×** | – | – | 1.1× | 5.9× | – |
| cache: warm, one edit | 333 | 2.8× | 2.4× | 8.8× | – | – | **1.2×** | 10× | – |
| watch: first build | 360 | 6.4× | 6.7× | 4.3× | 1.2× | 0.98× | 1.4× | 8.7× | **0.60×** |
| watch: first build, warm cache | 360 | 1.4× | 0.80× | **0.57×** | – | – | 0.97× | 5.7× | – |
| watch: rebuild, own time | 301 | 2.3× | 1.2× | **0.31×** | 0.80× | 0.56× | 2.0× | 7.3× | 0.62× |
| watch: rebuild, edit → output | 301 (1.4×) | 2.4× | 1.2× | **0.36×** | 0.82× | 0.57× | 2.0× | 7.3× | 0.73× |

## Ours against Turbopack

Our time as a multiple of Turbopack's: below 1× ours is faster. Each cell is the faster of ours or ours-serial; † where that is ours-serial. – where Turbopack has no such mode or never shows the edit.
On three, Turbopack drops the edited statement (the package says it has no side effects), so its
rebuild there had less to do.

| | zod | three | datefns | rx | manyzod | large |
|---|---|---|---|---|---|---|
| one-shot | 0.33× | 0.27× | 0.46× | 0.42× | 0.16× | 0.10× |
| one-shot --minify | 0.33× | 0.22× | 0.55× | 0.41× | 0.13× | 0.07× |
| cache: cold | 0.45× | 0.26× | 0.77× | 0.74× | 0.34× | 0.55× |
| cache: warm, unchanged | 0.96× | 0.48× | 0.89× | 0.86×† | 1.6× | 4.2×† |
| cache: warm, one edit | 0.40× | 1.1× | 0.67× | 0.59× | 0.21× | 0.27×† |
| watch: first build | 0.40× | 0.25×† | 0.72× | 0.68× | 0.44× | 1.5× |
| watch: first build, warm cache | 0.66× | 0.40× | 0.71× | 0.70×† | 0.35× | 1.4×† |
| watch: rebuild, own time | 0.33×† | 2.9×† | 1.0×† | 0.77×† | 2.0×† | 3.9×† |
| watch: rebuild, edit → output | 0.26×† | – | 0.61×† | 0.47×† | 1.4×† | 3.5×† |

Notes on the cells:

- **three**: its package.json says it has no side effects, so Turbopack, Vite, Rolldown, Rspack and
  webpack drop the edit's statement (a `console.log` at the top of a module). Their rebuilds
  happened but had less to do, and Turbopack's warm cache run after the edit did too. Ours and
  esbuild keep the statement. Turbopack dev never serves a chunk with the edit, so its edit → output
  cell is empty.
- **Bun**: on Linux, `bun build --watch` never rebuilds after an edit to a file under `node_modules`
  (on macOS it does), so its rebuild cells are empty except on the large app, whose edit is to its own
  file.

## What it says

**One-shot.** Bun is fastest everywhere, then esbuild. Ours takes 1.1–1.7× esbuild's time
(minified: 1.2–2.1×), with the parallel plan. The serial plan takes 1.2–3.8× as long again. Rolldown is close
to esbuild. Turbopack's CLI and webpack are the slowest.

**Persistent cache.** On zod, datefns and rx ours is fastest cold, warm, and warm after an edit
(warm and unchanged: 35–39 ms, mostly process start and reading the cache; Turbopack 36–44 ms). On
three, Rspack's cold run is 121 ms to our 128. Ours falls behind as apps grow. On twelve copies of
zod, Turbopack's warm run is 64 ms to our 103, and Rspack's warm run after an edit is 171 ms to our
184. On 10,000 modules, Turbopack's warm run is 99 ms to our 420–425, and Rspack's warm run after an
edit is 390 ms to our 793–935. Our cold cache run there is 2.0 s, five times our one-shot.

**Watching.** A watcher's first build from a warm cache is fastest for ours on every app but the
large one, where Turbopack takes 205 ms to our 289 (serial) or 496 (parallel). Rebuilds after one
edit are 1.5–2.9× faster with the serial plan than with the parallel one, on every app. With it,
ours has the fastest rebuild on zod (3.9 ms; Rolldown 10, Turbopack 12), rx (6.0 ms; Turbopack 7.8)
and three (22 ms edit → output, with the edit kept). On datefns it ties Turbopack (8.3 ms to 8.0).
Turbopack is fastest on twelve copies of zod (17 ms to our 34) and by far on 10,000 modules: 94 ms
to our 362. There ours is slower than Rolldown (168 ms), Bun (186 ms) and Vite (240 ms), which
rebuild everything after an edit, and esbuild's `rebuild()` (301 ms), though its edit → output (372 ms) beats esbuild's polling
watch (421 ms). A watcher's
first build without a cache costs ours 2.3–2.4 s on the large app, six times its parallel one-shot
(394 ms), for the 305,193 answers it records.

**Edit → output** is what a user waits for. esbuild's watch mode polls, so it adds about 100 ms to
its rebuild (zod: 17 ms to rebuild, 121 ms until the file is written). Turbopack dev adds 6–13 ms
for noticing the edit and serving the chunk. Rolldown and Vite add 3–6 ms. Ours adds 0–3 ms (10–25 ms
on the large app, whose output is 950 KB).

### Why our rebuild is slow on 10,000 modules

The rebuild recomputes 23 answers, the same number as on zod. The time goes to checking the others.
Laps (`--timing`) of one rebuild on the large app:

| lap | `--pipeline=full` | `--pipeline=single` |
|---|---|---|
| load: parse files ahead | 261 ms | 170 ms |
| link: modules | 28 ms | 26 ms |
| link: facts and Datalog | 58 ms | 67 ms |
| naming | 105 ms | 108 ms |
| print | 60 ms | 40 ms |
| whole rebuild | 520 ms, 7.2 s CPU | 417 ms, 0.4 s CPU |

- **"Parse files ahead" visits every module.** For one edited file it spends 170 ms going through
  all 10,191 inputs, about 17 µs each, although the watcher already says which file changed.
- **The parallel plan makes rebuilds worse.** Under `--pipeline=full` the same rebuild uses 7.2 s of
  CPU across workers with nothing to do, and takes longer than serial. On the small apps too, a
  serial rebuild takes 35–65% of the parallel one's time. The instructions counted for ours in `results.md` include
  those workers spinning.
- **Naming** is 105 ms of every rebuild, and Datalog another 58–67 ms.

Turbopack's rebuild on the same app takes 94 ms.

## How each tool is measured

- **Fresh processes** are timed from outside: wall time, instructions retired (perf stat) and peak
  memory (GNU time). Nothing is shared between runs except the cache being measured.
- **Persistent caches**: ours `--cache`; Turbopack `build --persistent-caching`; webpack's
  filesystem cache and Rspack's persistent cache, written on `compiler.close()`. esbuild, Vite,
  Rolldown and Bun have none. A cold run starts with the cache empty and writes it.
- **Watchers**: ours `--watch --watch-interval=5`; esbuild `context()`, with `rebuild()` for the
  own time and `watch()` for edit → output; Turbopack `dev --eager-compile --log-detail` (its own
  time is the update's event line; with a cache, `--persistent-caching`, stopped with SIGINT so it
  saves); Vite `build.watch`; Rolldown `watch()`; webpack and Rspack `compiler.watch()`; Bun
  `bun build --watch`. A first build is timed from the process's start until its output is written
  (Turbopack: until every chunk its page names is served). "build" in `results.md` is the tool's
  own time for it.
- **Edits** are written atomically (a rename), a new statement at the top of the module each time,
  never the same twice. Each rebuild is checked to contain the edit; webpack and Rspack wait for the
  build whose output has it (one may finish a build it began before the edit landed).
- webpack and Rspack are told to check `node_modules` like any other file (`snapshot.managedPaths`
  and `immutablePaths` empty; Rspack's watcher also ignores `node_modules` unless told otherwise).
  By default they trust a package's files while its version is the same, and would never see the
  edit. Our default strategy checks them too.
- Turbopack is the standalone CLI, not `next build`/`next dev`. Its persistent cache did not work as
  released. A CLI built from a working tree with changes turns the cache off. `build` never wrote
  the cache, because it leaked its engine instead of stopping it. It ran with dependency tracking
  off, so a warm cache served a stale bundle after an edit. And `dev` stopped by SIGINT exited without
  saving. `benchmarks/bundlers/turbopack-cli-cache.patch` does what Next.js does in each case (see
  `benchmarks/bundlers/README.md`). With it, a warm cache after an edit has the edit, checked on
  every run.
