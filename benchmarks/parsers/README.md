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
  the clock stops. The best of three such processes.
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

Linux, AMD Ryzen AI Max+ 395. Throughput in MB/s, from the best time of each file, summed:

| Parser | big JS (8 files, 18 MB) | big TS (5 files, 6 MB) | node_modules JS (14,631 files, 188 MB) | VS Code TS (11,930 files, 196 MB) | peak memory, typescript.js |
|---|---|---|---|---|---|
| Oxc (Rust) | 323.2 | 445.7 | 366.3 | 387.3 | 77 MB |
| **ours** | 262.2 | 287.6 | 189.8 | 192.8 | 248 MB |
| SWC (Rust) | 117.7 | 156.1 | 100.3 | 138.5 | 154 MB |
| ours, parse + early errors | 97.1 | 128.1 |  |  |  |
| Oxc, raw transfer (JS API) | 97.0 | 114.6 | 84.2 | 83.5 | 361 MB |
| meriyah | 90.0 |  | 67.9 |  | 246 MB |
| esbuild (Go) | 54.1 | 60.3 | 57.0 | 58.1 | 136 MB |
| esbuild (Go, one thread) | 50.2 | 67.4 | 55.8 | 56.1 |  |
| acorn | 32.6 |  | 19.5 |  | 263 MB |
| Babel | 30.5 | 30.0 | 21.0 | 31.1 | 486 MB |
| esbuild transform (JS API, parses and prints) | 29.7 | 31.3 | 12.0 | 13.5 | 164 MB |
| TypeScript | 27.7 | 32.0 | 22.7 | 29.4 | 388 MB |
| Oxc, JSON (JS API) | 25.2 | 24.3 | 18.9 | 13.4 | 900 MB |
| SWC (JS API) | 11.9 | 14.9 | 9.6 | 13.1 | 976 MB |

typescript.js (9.1 MB), best parse: Oxc (Rust) 34 ms; ours 36 ms; SWC (Rust) 85 ms; Oxc, raw transfer (JS API) 104 ms; ours, parse + early errors 106 ms; meriyah 113 ms; esbuild (Go) 173 ms; esbuild (Go, one thread) 197 ms; acorn 289 ms; esbuild transform (JS API, parses and prints) 289 ms; Babel 316 ms; TypeScript 326 ms; Oxc, JSON (JS API) 378 ms; SWC (JS API) 815 ms.

Files no parser read are left out of its corpus figure: two `@webassemblyjs` sources written in Flow,
which every parser but TypeScript refuses (Oxc refuses four more), and in VS Code one file that uses
`using` declarations, which our grammar does not have yet.

## Earlier

On 2026-11-13 (Apple M2 Max, the older versions of each parser, this repository at `83941dc`) ours was
99.3 MB/s on the big JS files, against Oxc's 282.6 and SWC's 146.3. The parser was made faster after
that run (`handoff.md`): rules that write into their caller's node, two-token prediction, and lexer byte
loops over a local index. The grammar did not change.
