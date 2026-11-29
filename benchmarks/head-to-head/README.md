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

Medians in ms. Fresh processes and first builds: wall time from the process's start. Rebuilds: "own
time" as the tool reports it; "edit → output" from the edit's write until the output on disk has it
(Turbopack dev: until it serves it). Fastest in bold.

### zod

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 50 | 84 | 30 | 151 | 145 | 80 | 105 | 432 | **24** |
| one-shot --minify | 57 | 89 | 30 | 173 | 142 | 87 | 147 | 960 | **24** |
| cache: cold | **72** | 106 | – | 161 | – | – | 121 | 628 | – |
| cache: warm, unchanged | **35** | 41 | – | 36 | – | – | 94 | 290 | – |
| cache: warm, one edit | **43** | 48 | – | 106 | – | – | 99 | 382 | – |
| watch: first build | 56 | 80 | 69 | 140 | 142 | 76 | 95 | 437 | **27** |
| watch: first build, warm cache | **31** | 33 | – | 48 | – | – | 101 | 288 | – |
| watch: rebuild, own time | 9.7 | **3.9** | 17 | 12 | 20 | 10 | 22 | 101 | – |
| watch: rebuild, edit → output | 10 | **5.0** | 121 | 19 | 25 | 14 | 26 | 104 | – |

### three

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 110 | 133 | 102 | 406 | 206 | 95 | 138 | 445 | **48** |
| one-shot --minify | 125 | 168 | 109 | 563 | 202 | 93 | 205 | 1336 | **53** |
| cache: cold | 128 | 137 | – | 488 | – | – | **121** | 590 | – |
| cache: warm, unchanged | **36** | 42 | – | 75 | – | – | 96 | 254 | – |
| cache: warm, one edit | 65 | 83 | – | **57** | – | – | 111 | 354 | – |
| watch: first build | 137 | 111 | 142 | 444 | 174 | 92 | 107 | 441 | **47** |
| watch: first build, warm cache | **32** | 37 | – | 80 | – | – | 101 | 249 | – |
| watch: rebuild, own time | 57 | 20 | 92 | **6.7** | 64 | 40 | 46 | 125 | – |
| watch: rebuild, edit → output | 59 | **22** | 186 | – | 68 | 45 | 50 | 130 | – |

### datefns

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 39 | 60 | 32 | 85 | 169 | 74 | 113 | 364 | **24** |
| one-shot --minify | 56 | 64 | 33 | 102 | 141 | 76 | 119 | 611 | **23** |
| cache: cold | **86** | 97 | – | 112 | – | – | 128 | 537 | – |
| cache: warm, unchanged | **39** | 45 | – | 44 | – | – | 142 | 288 | – |
| cache: warm, one edit | **47** | 61 | – | 70 | – | – | 148 | 340 | – |
| watch: first build | 67 | 82 | 72 | 93 | 142 | 71 | 104 | 354 | **27** |
| watch: first build, warm cache | **32** | 35 | – | 46 | – | – | 107 | 274 | – |
| watch: rebuild, own time | 16 | 8.3 | 17 | **8.0** | 14 | 9.0 | 32 | 70 | – |
| watch: rebuild, edit → output | 17 | **8.8** | 21 | 14 | 17 | 12 | 35 | 74 | – |

### rx

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 36 | 56 | 29 | 85 | 166 | 74 | 88 | 296 | **21** |
| one-shot --minify | 42 | 61 | 30 | 101 | 149 | 76 | 99 | 517 | **19** |
| cache: cold | **79** | 83 | – | 107 | – | – | 99 | 442 | – |
| cache: warm, unchanged | 37 | **36** | – | 42 | – | – | 92 | 265 | – |
| cache: warm, one edit | **45** | 50 | – | 76 | – | – | 97 | 323 | – |
| watch: first build | 61 | 72 | 60 | 88 | 140 | 71 | 80 | 292 | **22** |
| watch: first build, warm cache | 33 | **32** | – | 46 | – | – | 80 | 249 | – |
| watch: rebuild, own time | 15 | **6.0** | 11 | 7.8 | 12 | 8.0 | 13 | 44 | – |
| watch: rebuild, edit → output | 15 | **6.7** | 116 | 14 | 15 | 12 | 16 | 49 | – |

### manyzod (twelve copies of zod)

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 155 | 594 | 115 | 963 | 268 | 113 | 173 | 1496 | **70** |
| one-shot --minify | 216 | 703 | 103 | 1715 | 227 | 152 | 478 | 6117 | **55** |
| cache: cold | 397 | 766 | – | 1171 | – | – | **188** | 1876 | – |
| cache: warm, unchanged | 103 | 119 | – | **64** | – | – | 152 | 688 | – |
| cache: warm, one edit | 184 | 190 | – | 884 | – | – | **171** | 1080 | – |
| watch: first build | 346 | 720 | 141 | 788 | 214 | 117 | 153 | 2921 | **63** |
| watch: first build, warm cache | **80** | 90 | – | 231 | – | – | 136 | 1259 | – |
| watch: rebuild, own time | 51 | 34 | 81 | **17** | 89 | 44 | 110 | 1272 | – |
| watch: rebuild, edit → output | 54 | 35 | 201 | **25** | 94 | 48 | 114 | 1290 | – |

### large (10,000 modules)

| | ours | ours-serial | esbuild | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 394 | 821 | 333 | 3791 | 356 | 239 | 493 | 2973 | **195** |
| one-shot --minify | 552 | 1023 | 308 | 7943 | 348 | 284 | 5606 | 6412 | **191** |
| cache: cold | 2016 | 2247 | – | 3675 | – | – | **557** | 4545 | – |
| cache: warm, unchanged | 425 | 420 | – | **99** | – | – | 380 | 1975 | – |
| cache: warm, one edit | 935 | 793 | – | 2920 | – | – | **390** | 3337 | – |
| watch: first build | 2307 | 2424 | 360 | 1560 | 445 | 353 | 511 | 3146 | **217** |
| watch: first build, warm cache | 496 | 289 | – | **205** | – | – | 348 | 2045 | – |
| watch: rebuild, own time | 699 | 362 | 301 | **94** | 240 | 168 | 614 | 2200 | 186 |
| watch: rebuild, edit → output | 724 | 372 | 421 | **107** | 246 | 173 | 617 | 2211 | 219 |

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
