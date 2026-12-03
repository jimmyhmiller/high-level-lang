# Head to head: every way a build runs, eight bundlers

Ours beside esbuild, Turbopack, Vite 8, Rolldown, Rspack, webpack and Bun, in each way a build
runs: a fresh process with no cache, a fresh process with a persistent cache (cold, warm, warm
after one edit), and a long-running watcher (its first build with and without a cache, and its
rebuild after one edit). A tool with no such mode shows –. `results.md` is the full table (least and
most beside each median, instructions, peak memory, our answers computed). `results.json` has every
sample.

Measured on Linux (`computer.jimmyhmiller.com`: AMD Ryzen AI Max+ 395, 16 cores / 32 threads,
Linux 7.0, Node 22.21), median of 7 runs: the other bundlers on 2026-11-29, ours again on 2026-11-30
after the fixes below (`results-ours.json`; `results.json` holds the first run of every tool). Load
average at the end was 2–7, from other users' jobs. The Mac was at load 60–130 those days, which
makes wall times there meaningless.

- **ours**: `esb` built `-O3` from 01a9d0d with hl 534d197 (Coil 32c95335, built on that host), every run with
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

`tools/bench.py --from=results.json,results-ours.json NAME=KIND:PATH…` renders these tables again: a
later file's tools replace an earlier one's.

## Turbopack in Next.js 16.5.0 (2026-12-02)

Everything below this section was measured against Turbopack at next.js 4ebb2b7a5b
(16.5.0-canary.31, 2026-10-29). This section is the release, v16.5.0 (62f94d4a9a), against ours at
c7f204e (hl 534d197, Coil 32c95335, `-O3`), with esbuild beside them, on the same machine: median of 7, all in
one session. Load average 3–8. Full table: `results-turbopack-16.5.md`; every sample:
`results-turbopack-16.5.json`.

Our time as a multiple of Turbopack's: below 1× ours is faster. Each side is the faster of its own
ways to run: ours, or ours-serial (†); Turbopack's `build` and `dev`, or its new `build --watch` (‡).

| | zod | three | datefns | rx | manyzod | large |
|---|---|---|---|---|---|---|
| one-shot | 0.39× | 0.66× | 0.69× | 0.64× | 0.23× | 0.16× |
| one-shot --minify | 0.42× | 0.65× | 0.84× | 0.58× | 0.19× | 0.22× |
| cache: cold | 0.50× | 0.67× | 0.94× | 0.86× | 0.47× | 0.53× |
| cache: warm, unchanged | 0.77× | 0.76× | 0.79×† | 0.72× | 0.63×† | 1.1× |
| cache: warm, one edit | 0.43× | 0.68× | 0.81× | 0.65× | 0.26×† | 0.21×† |
| watch: first build | 0.41× | 0.67×† | 0.84× | 0.82×‡ | 0.48× | 1.1× |
| watch: first build, warm cache | 0.92×‡ | 0.98×‡ | 0.86×†‡ | 0.94×‡ | 0.69×‡ | 1.3×‡ |
| watch: rebuild, edit → output | 0.20×† | 0.52×‡ | 0.32×† | 0.19×† | 0.71×† | 1.2×† |

- **Ours is faster in 44 of 48 cells.** The four it loses are all the large app (10,000 modules):
  warm and unchanged (97 ms to 92), a watcher's first build (1.49 s to 1.38), that build from a warm
  cache (89 ms to 71), and a rebuild (90 ms to 74). The large app run again with the tools in the
  reverse order loses the same four (98 to 87, 1.44 s to 1.38, 90 to 71, 80 to 73;
  `results-turbopack-16.5-large-repeat.json`).
- **Turbopack got faster.** Against canary.31 its one-shot builds take 0.63–0.81× the time, minified
  0.33–0.78×, a warm cache after an edit 0.57–0.86×, and the large app's rebuild 0.69× (107 ms to 74),
  which is what turned that cell from ours to theirs. Ours has not changed beyond noise, except
  minified datefns and rx (1.2×), not looked into.
- **No one Turbopack watcher wins both large watch cells.** `build --watch` starts from a warm cache
  in 71 ms but takes 1.70 s to rebuild; `dev` rebuilds in 74 ms but takes 192 ms to start from a warm
  cache. Ours does both in 90.
- **Our default plan is the serial one**, which also loses to Turbopack on other cells: a cold cache
  on datefns and rx, a watcher's first build on datefns, rx and manyzod, and by 1–3 ms a watcher's
  first build from a warm cache on zod and three.

**The CLI.** v16.5.0 saves its persistent cache when `build` and `dev` stop, so most of the old patch
is no longer needed. `build --persistent-caching` still runs with dependency tracking off, where
`next build` turns it on (`dependencyTracking: persistentCaching`): as released, a warm cache after an
edit gave the old bundle in every one of 6 runs (zod and three). `benchmarks/bundlers/turbopack-cli-cache-16.5.0.patch`
is that one line, committed before building, as a dirty tree turns the cache off.

Reproduce, with the patched CLI at `$T`:

```sh
python3 tools/bench.py --runs=7 --apps=zod,three,datefns,rx,manyzod,large --out=results.md \
  ours=esb:out/bin-o3/esb:--pipeline=full ours-serial=esb:out/bin-o3/esb \
  esbuild=esbuild:tests/node_modules/esbuild turbopack=turbopack:$T turbopack-watch=turbopack:$T:build-watch
```

## The apps

| app | what | the edit |
|---|---|---|
| zod | `tests/apps/zod.js`, 96 modules | a statement added at the top of a module in the middle of the bundle, in `node_modules` |
| three | `tests/apps/three.js` | a statement at the start of `Vector3.applyMatrix4` in `three.core.js`, which the app calls (see the notes) |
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
| one-shot | 30 | 1.6× | 2.8× | 5.1× | 4.9× | 2.7× | 3.5× | 14× | **0.83×** |
| one-shot --minify | 30 | 1.8× | 2.7× | 5.7× | 4.7× | 2.9× | 4.9× | 32× | **0.77×** |
| cache: cold | 30 | **2.2×** | 3.3× | 5.4× | – | – | 4.0× | 21× | – |
| cache: warm, unchanged | 30 | **0.87×** | 0.98× | 1.2× | – | – | 3.2× | 9.7× | – |
| cache: warm, one edit | 30 | **1.2×** | 1.5× | 3.6× | – | – | 3.3× | 13× | – |
| watch: first build | 69 | 0.68× | 1.2× | 2.0× | 2.0× | 1.1× | 1.4× | 6.3× | **0.37×** |
| watch: first build, warm cache | 69 | **0.34×** | 0.38× | 0.69× | – | – | 1.5× | 4.1× | – |
| watch: rebuild, own time | 17 | 0.22× | **0.19×** | – | 1.2× | 0.60× | 1.3× | 6.1× | 0.48× |
| watch: rebuild, edit → output | 17 (7.3×) | **0.26×** | 0.27× | 1.1× | 1.5× | 0.84× | 1.6× | 6.3× | 0.83× |

### three

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 69 | 1.4× | 2.0× | 3.6× | 2.9× | 1.3× | 2.0× | 6.6× | **0.66×** |
| one-shot --minify | 65 | 1.8× | 2.5× | 4.5× | 2.7× | 1.6× | 3.0× | 20× | **0.76×** |
| cache: cold | 69 | **1.6×** | 2.0× | 3.7× | – | – | 2.0× | 9.0× | – |
| cache: warm, unchanged | 69 | **0.34×** | 0.42× | 0.55× | – | – | 1.5× | 3.7× | – |
| cache: warm, one edit | 69 | **1.3×** | 1.5× | 2.9× | – | – | 2.1× | 6.9× | – |
| watch: first build | 102 | 1.2× | 1.1× | 2.5× | 1.7× | 0.94× | 1.1× | 4.5× | **0.45×** |
| watch: first build, warm cache | 102 | **0.27×** | 0.28× | 0.53× | – | – | 0.88× | 2.5× | – |
| watch: rebuild, own time | 50 | 1.1× | 1.3× | – | 1.2× | 0.82× | 0.92× | 2.2× | **0.54×** |
| watch: rebuild, edit → output | 50 (3.3×) | 1.2× | 1.3× | 3.0× | 1.3× | 0.95× | 1.0× | 2.3× | **0.72×** |

### datefns

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 32 | 1.2× | 2.0× | 2.7× | 5.3× | 2.3× | 3.5× | 11× | **0.73×** |
| one-shot --minify | 33 | 1.5× | 2.0× | 3.1× | 4.3× | 2.3× | 3.6× | 19× | **0.68×** |
| cache: cold | 32 | **2.4×** | 3.4× | 3.5× | – | – | 4.0× | 17× | – |
| cache: warm, unchanged | 32 | **0.84×** | 1.0× | 1.4× | – | – | 4.4× | 9.0× | – |
| cache: warm, one edit | 32 | **1.2×** | 1.6× | 2.2× | – | – | 4.6× | 11× | – |
| watch: first build | 72 | 0.79× | 1.3× | 1.3× | 2.0× | 0.99× | 1.5× | 4.9× | **0.36×** |
| watch: first build, warm cache | 72 | **0.37×** | 0.43× | 0.64× | – | – | 1.5× | 3.8× | – |
| watch: rebuild, own time | 17 | 0.28× | **0.20×** | – | 0.84× | 0.54× | 1.9× | 4.2× | 0.48× |
| watch: rebuild, edit → output | 17 (1.3×) | 0.33× | **0.24×** | 0.86× | 1.0× | 0.75× | 2.1× | 4.5× | 1.0× |

### rx

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 29 | 1.3× | 1.9× | 2.9× | 5.7× | 2.5× | 3.0× | 10× | **0.67×** |
| one-shot --minify | 30 | 1.2× | 2.0× | 3.4× | 4.9× | 2.5× | 3.3× | 17× | **0.64×** |
| cache: cold | 29 | **2.3×** | 3.1× | 3.7× | – | – | 3.4× | 15× | – |
| cache: warm, unchanged | 29 | **0.95×** | 1.1× | 1.4× | – | – | 3.1× | 9.0× | – |
| cache: warm, one edit | 29 | **1.4×** | 1.5× | 2.6× | – | – | 3.3× | 11× | – |
| watch: first build | 60 | 0.89× | 1.2× | 1.5× | 2.3× | 1.2× | 1.3× | 4.9× | **0.38×** |
| watch: first build, warm cache | 60 | **0.44×** | 0.44× | 0.78× | – | – | 1.3× | 4.2× | – |
| watch: rebuild, own time | 11 | 0.32× | **0.21×** | – | 1.1× | 0.71× | 1.2× | 3.9× | 0.44× |
| watch: rebuild, edit → output | 11 (10×) | 0.39× | **0.27×** | 1.3× | 1.4× | 1.0× | 1.4× | 4.3× | 1.2× |

### manyzod (twelve copies of zod)

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 115 | 1.3× | 5.1× | 8.4× | 2.3× | 0.98× | 1.5× | 13× | **0.61×** |
| one-shot --minify | 103 | 2.2× | 6.7× | 17× | 2.2× | 1.5× | 4.6× | 60× | **0.54×** |
| cache: cold | 115 | 3.3× | 6.5× | 10× | – | – | **1.6×** | 16× | – |
| cache: warm, unchanged | 115 | **0.33×** | 0.38× | 0.56× | – | – | 1.3× | 6.0× | – |
| cache: warm, one edit | 115 | **1.2×** | 1.3× | 7.7× | – | – | 1.5× | 9.4× | – |
| watch: first build | 141 | 2.1× | 5.1× | 5.6× | 1.5× | 0.83× | 1.1× | 21× | **0.48×** |
| watch: first build, warm cache | 141 | **0.25×** | 0.28× | 1.6× | – | – | 0.97× | 8.9× | – |
| watch: rebuild, own time | 81 | 0.17× | **0.16×** | – | 1.1× | 0.54× | 1.4× | 16× | 0.47× |
| watch: rebuild, edit → output | 81 (2.5×) | 0.19× | **0.18×** | 0.31× | 1.2× | 0.59× | 1.4× | 16× | 0.76× |

### large (10,000 modules)

| | esbuild (ms) | ours | ours-serial | turbopack | vite | rolldown | rspack | webpack | bun |
|---|---|---|---|---|---|---|---|---|---|
| one-shot | 333 | 1.2× | 2.5× | 11× | 1.1× | 0.72× | 1.5× | 8.9× | **0.59×** |
| one-shot --minify | 308 | 1.8× | 3.3× | 26× | 1.1× | 0.92× | 18× | 21× | **0.62×** |
| cache: cold | 333 | 5.0× | 6.5× | 11× | – | – | **1.7×** | 14× | – |
| cache: warm, unchanged | 333 | 0.32× | 0.31× | **0.30×** | – | – | 1.1× | 5.9× | – |
| cache: warm, one edit | 333 | 1.6× | 1.6× | 8.8× | – | – | **1.2×** | 10× | – |
| watch: first build | 360 | 3.9× | 6.4× | 4.3× | 1.2× | 0.98× | 1.4× | 8.7× | **0.60×** |
| watch: first build, warm cache | 360 | **0.27×** | 0.27× | 0.57× | – | – | 0.97× | 5.7× | – |
| watch: rebuild, own time | 301 | 0.27× | **0.24×** | – | 0.80× | 0.56× | 2.0× | 7.3× | 0.62× |
| watch: rebuild, edit → output | 301 (1.4×) | 0.30× | **0.28×** | 0.36× | 0.82× | 0.57× | 2.0× | 7.3× | 0.73× |

## Ours against Turbopack (canary.31; for 16.5.0 see the top)

Our time as a multiple of Turbopack's: below 1× ours is faster. Each cell is the faster of ours or ours-serial; † where that is ours-serial. – where Turbopack has no such mode or never shows the edit.
A rebuild is compared by edit → output: Turbopack dev reports no time of its own that is its
rebuild's (see the notes).

| | zod | three | datefns | rx | manyzod | large |
|---|---|---|---|---|---|---|
| one-shot | 0.31× | 0.39× | 0.45× | 0.47× | 0.16× | 0.10× |
| one-shot --minify | 0.31× | 0.41× | 0.48× | 0.36× | 0.13× | 0.07× |
| cache: cold | 0.41× | 0.44× | 0.68× | 0.62× | 0.32× | 0.45× |
| cache: warm, unchanged | 0.72× | 0.62× | 0.61× | 0.66× | 0.59× | 1.0×† |
| cache: warm, one edit | 0.34× | 0.44× | 0.55× | 0.53× | 0.16× | 0.18×† |
| watch: first build | 0.34× | 0.43×† | 0.61× | 0.60× | 0.38× | 0.91× |
| watch: first build, warm cache | 0.50× | 0.51× | 0.58× | 0.56× | 0.15× | 0.47× |
| watch: rebuild, edit → output | 0.22× | 0.41× | 0.28×† | 0.21×† | 0.57×† | 0.79×† |

Notes on the cells:

- **three**: the edit is inside a function the app calls, which every bundler must keep. The first
  run put it at the top of `three.module.js`, the middle of three's sources; but the app uses that
  module only for what it passes on from `three.core.js`, and Turbopack, webpack, Rspack, Rolldown
  and Vite skip such a module of a package that says it has no side effects, so the edit never
  reached their output, while esbuild and ours keep the module and had more to do. That run is in
  `results.json`; three's cells here are from `results-three.json` (every tool, the new edit).
- **Turbopack has no own time.** What its `--log-detail` event says an update took leaves out the
  work Turbopack dev does for a chunk when the chunk is asked for, after the event: on three the
  event says 7.6 ms, and the edit is in what it serves 149 ms after it was written. Its rebuild is
  the edit → output measurement, taken from outside as every tool's is (the event's figure is kept
  in `results-three.json` beside each sample, `event`, and shown nowhere).
- **Bun**: on Linux its watcher watches a file under `node_modules` by itself, not its directory, and
  misses a file replaced by a rename, as every other tool's edits are written (whole, then moved
  into place, so no watcher reads half of one). Bun's edits are written in place, as an editor that
  saves in place writes them (`results-bun.json`). The first run left its rebuild cells empty.

## What it says

Turbopack here is canary.31; 16.5.0 is faster, and takes the large app's rebuild and warm start (above).

**One-shot.** Bun is fastest everywhere, then esbuild. Ours takes 1.2–1.6× esbuild's time
(minified: 1.2–2.2×), with the parallel plan; the serial plan takes 1.4–3.9× as long again. Rolldown
is close to esbuild. Turbopack's CLI and webpack are the slowest.

**Persistent cache.** Ours is fastest warm and unchanged on every app but the large one (24–38 ms;
Turbopack 36–64 ms on the same apps), where it ties Turbopack (102 ms to 99), and fastest warm
after an edit everywhere but the large app, where Rspack's is 390 ms to our 532. Our cold cache
runs are slower than Rspack's on the two big apps (large: 1.65 s to 557 ms).

**Watching.** A watcher's first build from a warm cache is fastest for ours on every app (large: 96
ms; Turbopack 205). A rebuild, from the edit's write until the output has it, is fastest for ours,
with the serial plan, on every app but three: zod 3.8 ms (Bun 13.8, Rolldown 14.0, Turbopack 18.9),
datefns 4.9 (Rolldown 12.5, Turbopack 14.3), rx 3.7 (Rolldown 11.8, Bun 14.0, Turbopack 14.3),
twelve copies of zod 17.2 (Turbopack 25.3), and 10,000 modules 85 ms (Turbopack 107, Rolldown 173,
Bun 219). On three, whose edit is to the 1.5 MB `three.core.js`, Bun takes 36 ms, Rolldown 48,
Rspack 52 and ours 61 (Vite 66, webpack 115, Turbopack 149, esbuild 163). A watcher's first build
without a cache, recording 305,193 answers, takes 1.42 s on the large app to Turbopack's 1.56 s.

**The parallel plan makes rebuilds worse.** It helps one-shots, but a rebuild under
`--pipeline=full` takes 1.5–2.1× the serial plan's time, its idle workers spinning; only on three,
whose edit reparses one 1.5 MB module, is it a little faster (61 ms to 63).

**What a watcher adds to its rebuild** (edit → output beside its own time): esbuild's watch mode
polls, about 100 ms (zod: 17 ms to rebuild, 121 ms until the file is written). Rolldown, Vite and
Rspack add 3–7 ms, Bun 6–9 ms (23 on twelve copies of zod, 33 on large). Ours adds about 1 ms on
zod, datefns and rx, 3 ms on three and on twelve copies of zod, and 12 ms on the large app, whose
output is 950 KB.

## Why we were slower, and what changed

The first run (`results.json`) had ours losing to Turbopack on the large app's rebuild (372 ms from
edit to output, to 107), on twelve copies of zod (35 to 25), and with a warm cache on both (large:
425 to 99). Only
22–23 answers were made again in a rebuild; the time was in finding out that the rest were current,
and in reading the cache. What was fixed (hl d4f5f9b and 73162f7, high-level-lang 99e2b3a):

- **Checking an answer called each thing it read.** A dirty answer is checked by bringing each of
  its reads up to date, through that read's memo: its key made and hashed some six times, even when
  the engine already knew the read was current. Five whole-program answers each read 20,000–50,000
  per-module answers. Now a read that is current, and checked by what it read, is settled by its
  revision (`dep-still-id?`).
- **Each worker's table of answers was emptied at every revision.** A tracked build moves the
  revision on at every change, so every lookup missed it, took the slow path, and wrote two entries
  back. An entry now keeps its node and the revision it last changed in, and is used while the node
  is current and unchanged (`rt/NearMark`). This alone took the large rebuild from 158 to 90 ms.
- **The module graph held every file's symbol table.** An edit to a body changed the graph, which
  walked all 10,000 modules again. The blocks are made apart from it now (`m.blocks-of`).
- **Linking's facts held byte offsets.** Each import's place (`import-at`, `reexport-at`) was a
  fact, so an edit that only moved text along relinked the program. The facts now say which module
  and symbol; an error finds the place again from the module's text.
- **Every warm run wrote the cache again.** A css setting with a default (`asset-directory = ""`)
  went back to it as each build's `with` ended, and was changed again by the next. Settings the
  build always gives have no default now.
- **Reading the cache made everything at once.** The graph's index by text (376,474 nodes) and its
  reverse edges (2.3 million) are now made the first time something needs them, which a run that
  finds nothing changed never does; the answers' indexes have their room made at once; the file
  hash works in four lanes. Large, warm and unchanged: 425 → 188 ms.

Then the two cells left (`results-ours.json` holds ours after all of it):

- **The warm, unchanged run** (large: 188 → 102 ms; Turbopack 99): the cache's graph is decoded on a
  thread of its own while the main thread reads the memos' indexes, and its reads (2.3 million) on a
  third; that thread then takes every input's stamp, which the first look for changes uses. The
  cache files are mapped, not read (a copy of 127 MB, and its page faults, gone), and the keys the
  indexes hold are views of the mapping, not copies.
- **A watcher's first build** (large: 1.9 → 1.42 s; Turbopack 1.56): a tracked build on 32 threads
  spent most of its time waiting for locks: 4.2 million times a thread gave its core away, against
  180,000 in a one-shot. With frame pointers (Coil dc042466, asked for to profile this) the waits
  are 72% each memo's store lock, which a tracked build takes for every answer, and 27% the
  dependency graph's lock. Past six threads more of them only wait longer (32: 1.89 s, 16: about
  1.9, 8: 1.40, 6: 1.39, 4: 1.47), so a strategy that tracks now runs on at most six (`threads 6`
  in `strategy incremental`). The memo stores' one lock each in a tracked build is what to change
  next: a one-shot's stores are in parts, each with its own.

Three's rebuild is slower than Bun's, Rolldown's and Rspack's (an edit to the 1.5 MB
`three.core.js` read and analysed again whole), though not than Turbopack's.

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
