# How fast the parser is, against others

`run.py` times our parser (`jsparse`, built `-O3`) against:
- **Native, parse only:** Oxc (`oxc_parser` 0.161) and SWC (`swc_ecma_parser` 48.1), from Rust (`rust/`, fat
  LTO, mimalloc, Rust 1.98), and esbuild's own `js_parser.Parse`, built inside a copy of esbuild 0.28.2
  (`esbuild/main.go`, Go 1.27). esbuild's parse also visits the tree: it binds scopes and folds constants,
  as a build does.
- **Through their JavaScript APIs, in Node 22:** acorn 8.19, meriyah 7.4, Babel 8.1, TypeScript 6.0.3's
  `createSourceFile` (TypeScript 7 is the Go port and has no in-process parser API), SWC 1.16's
  `parseSync`, Oxc 0.161's `parseSync` (its AST made a JavaScript object, as JSON or by raw transfer), and
  esbuild's `transformSync`, which has no parse-only form and prints as well.

Every parser is timed the same way, one parser per fresh process:
- **Big files:** three untimed parses, then the best and the median of 15 timed ones. The table uses the
  best.
- **Corpora:** every file read and its goal settled first (a module, else a script; ours, as the bundler
  parses: a script, else with top-level `await`), then one timed parse of each file, the tree let go after
  the clock stops.
- **Passes:** all of the above three times over, every parser once per file and corpus in each pass, so
  load from elsewhere on the shared machine falls on every parser alike; each parser's best pass is kept.
  (Run one after another instead, two runs of the same build differed by up to 40% for one parser.)
- **Memory:** peak resident memory parsing typescript.js once (the goal settled, then one parse).

Everything is on one thread, except that `esbuild (Go)` lets Go's garbage collector use the other cores.
The parsers, and the packages the big files come from, are pinned in `package.json`; the Rust crates in
`rust/Cargo.toml`. The JavaScript corpus is every `.js`, `.cjs` and `.mjs` file under `tests/`,
`benchmarks/bundlers/` and this directory's `node_modules`; the TypeScript corpus is VS Code 1.148.0's
`src/` (`.ts`, not `.d.ts`), and its four biggest sources outside tests join checker.ts as the big TS
files.

Run `npm ci` here, build `out/bin-o3/jsparse` (`tools/build-tools.sh -O3`, or just
`compiler/boot/jsparse.coil`), then `python3 run.py --vscode DIR`. It needs cargo and go. `run.py
--render` rewrites `out/results.md` from `out/results.json`.

## Results (2026-11-30, `results.json`)

Linux, AMD Ryzen AI Max+ 395, this repository at `99e1c8d`. Throughput in MB/s, from the best time of
each file, summed:

| Parser | big JS (8 files, 18 MB) | big TS (5 files, 6 MB) | node_modules JS (14,631 files, 188 MB) | VS Code TS (11,930 files, 196 MB) | peak memory, typescript.js |
|---|---|---|---|---|---|
| Oxc (Rust) | 444.6 | 472.1 | 363.8 | 391.9 | 77 MB |
| **ours** | 271.5 | 290.5 | 183.8 | 192.5 | 248 MB |
| SWC (Rust) | 125.6 | 165.1 | 102.8 | 140.0 | 154 MB |
| meriyah | 106.1 |  | 68.9 |  | 245 MB |
| ours, parse + early errors | 100.1 | 140.3 |  |  |  |
| Oxc, raw transfer (JS API) | 99.9 | 130.9 | 84.9 | 85.8 | 363 MB |
| esbuild (Go) | 56.4 | 66.9 | 47.2 | 68.5 | 138 MB |
| esbuild (Go, one thread) | 53.6 | 70.8 | 56.2 | 64.8 |  |
| acorn | 33.9 |  | 27.1 |  | 262 MB |
| Babel | 31.8 | 31.8 | 26.2 | 31.7 | 487 MB |
| esbuild transform (JS API, parses and prints) | 30.8 | 34.8 | 13.3 | 16.8 | 164 MB |
| TypeScript | 28.7 | 32.3 | 23.0 | 29.6 | 381 MB |
| Oxc, JSON (JS API) | 25.5 | 24.2 | 18.6 | 16.9 | 901 MB |
| SWC (JS API) | 12.4 | 14.9 | 9.7 | 13.2 | 1,217 MB |

typescript.js (9.1 MB), best parse: Oxc (Rust) 20 ms; ours 34 ms; SWC (Rust) 79 ms; meriyah 91 ms; Oxc, raw transfer (JS API) 101 ms; ours, parse + early errors 102 ms; esbuild (Go) 166 ms; esbuild (Go, one thread) 188 ms; acorn 276 ms; esbuild transform (JS API, parses and prints) 291 ms; Babel 299 ms; TypeScript 312 ms; Oxc, JSON (JS API) 374 ms; SWC (JS API) 768 ms.

Oxc parses 1.6 times as fast as ours on the big files and 2.0 times on the corpora. Ours is 1.4 (VS
Code) to 2.2 (big JS) times as fast as SWC's parser, 2.8 to 4.8 times esbuild's, and faster than every
parser that runs in JavaScript. Checking early errors after the parse takes another 1.1 (big TS) to 1.7
(big JS) times the parse; on typescript.js, 34 ms to parse and 68 more to check.

Files no parser read are left out of its corpus figure: two `@webassemblyjs` sources written in Flow,
which every parser but TypeScript refuses (Oxc refuses four more). The first run of this benchmark found
one VS Code file ours refused, for its `using` declarations, which the grammar did not have; it has
them now (`99e1c8d`).

## Earlier

On 2026-11-13 (Apple M2 Max, the older versions of each parser, this repository at `83941dc`) ours was
99.3 MB/s on the big JS files, against Oxc's 282.6 and SWC's 146.3. The parser was made faster after
that run (`handoff.md`): rules that write into their caller's node, two-token prediction, and lexer byte
loops over a local index. The grammar did not change.
