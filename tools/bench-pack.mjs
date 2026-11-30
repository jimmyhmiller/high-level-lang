// webpack's and Rspack's builds, for tools/bench.py. Prints JSON on its last line.
//   once:  one compiler.run() in this process, then compiler.close() (which is when a persistent
//          cache is written), then exit; bench.py times the process from outside
//   watch: compiler.watch(): the first build, then after each edit to one module, the compiler's
//          own time for the rebuild (stats) and the time from the edit's write until the bundle is
//          written (noticing the edit included). Prints FIRST when the first build is written.
//   usage: node bench-pack.mjs webpack|rspack PACKAGE-DIR ROOT ENTRY MODULE once|watch EDITS [--minify] [--cache=DIR]
//
// Both are told to look at node_modules as at any other file (snapshot.managedPaths and
// immutablePaths empty): by default they trust a package's files while its package.json's version is
// the same, and the edit here is to a file in a package. Our default strategy looks at them too.
// Rspack's watcher also leaves node_modules out unless told otherwise (watchOptions.ignored).
import fs from "fs";
import path from "path";
import { pathToFileURL } from "url";

const [kind, pkg, root, entry, module, mode, edits, ...flags] = process.argv.slice(2);
const minify = flags.includes("--minify");
const cacheDir = flags.find((f) => f.startsWith("--cache="))?.slice(8);
const exported = await import(pathToFileURL(path.join(pkg, kind === "rspack" ? "dist/index.js" : "lib/index.js")).href);
const bundler = kind === "rspack" ? (exported.rspack ?? exported.default.rspack) : exported.default;
const file = path.join(root, module);
const original = fs.readFileSync(file, "utf8");
// Where bench.py puts each edit's new statement (BENCH_EDIT_AT, the top when unset).
const editAt = Number(process.env.BENCH_EDIT_AT ?? 0);
const edited = (marker) => original.slice(0, editAt) + `console.log("${marker}");\n` + original.slice(editAt);
const outDir = path.join(root, "out", kind);

const write = (text) => {
  fs.writeFileSync(file + ".bench-tmp", text);
  fs.renameSync(file + ".bench-tmp", file);
};

const cache = !cacheDir ? false
  : kind === "rspack" ? { type: "persistent", storage: { type: "filesystem", directory: cacheDir } }
  : { type: "filesystem", cacheDirectory: cacheDir };

const compiler = bundler({
  mode: "production", context: root, target: ["web", "es2022"], entry: path.join(root, entry), devtool: false, cache,
  snapshot: { managedPaths: [], immutablePaths: [] },
  plugins: [new bundler.DefinePlugin({ "process.env.NODE_ENV": '"production"' })],
  output: { path: outDir, filename: "[name].js", module: true, chunkFormat: "module", chunkLoading: "import", publicPath: "auto", clean: true },
  experiments: { outputModule: true },
  optimization: { minimize: minify, usedExports: true, concatenateModules: true, runtimeChunk: false },
  infrastructureLogging: { level: "error" },
  stats: "errors-warnings",
});

const failed = (stats) => stats.hasErrors() ? new Error(stats.toString({ all: false, errors: true })) : null;

if (mode === "once") {
  await new Promise((resolve, reject) => {
    compiler.run((error, stats) => {
      compiler.close((closeError) => {
        const e = error || closeError || failed(stats);
        e ? reject(e) : resolve();
      });
    });
  });
  process.exit(0);
}

// Each build the watcher finishes: when, its own time, and whether its output has the edit being
// waited for. A watcher may finish a build it began before the edit landed (the edit's write is
// a rename, which some report as more than one change): that build is not the edit's.
const outFile = path.join(outDir, "main.js");
let marker = null, builds = [], wake = null, failure = null;
let t = performance.now();
const watching = compiler.watch({ aggregateTimeout: 0, poll: false, ignored: /[\\/]\.git[\\/]/ }, (error, stats) => {
  const at = performance.now();
  const e = error || failed(stats);
  if (e) failure = e;
  else builds.push({ at, own: stats.endTime - stats.startTime, has: marker !== null && fs.readFileSync(outFile, "utf8").includes(marker) });
  wake?.();
});
const built = (timeout) => new Promise((resolve) => {
  const timer = setTimeout(() => { wake = null; resolve(); }, timeout);
  wake = () => { clearTimeout(timer); wake = null; resolve(); };
});
const rethrow = () => { if (failure) throw failure; };
while (builds.length === 0) { await built(300000); rethrow(); }
const first = builds[0].at - t;
process.stdout.write("FIRST\n");
const rebuilds = [], own = [];
let missing = 0;
for (let i = 1; i <= Number(edits); i++) {
  // Let the watcher settle (it compares times against when the last build started).
  await new Promise((r) => setTimeout(r, 300));
  marker = `bench edit ${kind} ${i} ${Date.now()}`;
  builds = [];
  t = performance.now();
  write(edited(marker));
  // The first build after the write whose output has the edit; when none does within 3 s of the
  // first build after it (a package that says it has no side effects may let the bundler drop a
  // statement made only for its effect), that first build, counted as missing the edit.
  const deadline = t + 30000;
  let got = null;
  while (!got) {
    const remaining = (builds.length ? Math.min(deadline, builds[0].at + 3000) : deadline) - performance.now();
    if (remaining <= 0) break;
    await built(remaining);
    rethrow();
    got = builds.find((b) => b.has) ?? null;
  }
  if (!got) {
    if (!builds.length) throw new Error(`${kind} never rebuilt after edit ${i}`);
    got = builds[0];
    missing++;
  }
  own.push(got.own);
  rebuilds.push(got.at - t);
}
marker = null;
write(original);
await new Promise((r) => watching.close(r));
await new Promise((r) => compiler.close(r));
console.log(JSON.stringify({ first, rebuilds, own, missing }));
process.exit(0);
