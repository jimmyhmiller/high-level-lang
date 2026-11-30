// Rolldown's builds (on its own, not through Vite), for tools/bench.py. Prints JSON on its last line.
//   once:  rolldown() and write() in this process, then exit; bench.py times the process from outside
//   watch: rolldown's watch(): the first build, then after each edit to one module, the build's own
//          time (BUNDLE_END's duration) and the time from the edit's write until the bundle is written
//          (noticing the edit included). Prints FIRST when the first build is written.
//   usage: node bench-rolldown.mjs ROLLDOWN-PACKAGE-DIR ROOT ENTRY MODULE once|watch EDITS [--minify]
import fs from "fs";
import path from "path";
import { pathToFileURL } from "url";

const [pkg, root, entry, module, mode, edits, ...flags] = process.argv.slice(2);
const { rolldown, watch } = await import(pathToFileURL(path.join(pkg, "dist", "index.mjs")).href);
const file = path.join(root, module);
const original = fs.readFileSync(file, "utf8");
// Where bench.py puts each edit's new statement (BENCH_EDIT_AT, the top when unset).
const editAt = Number(process.env.BENCH_EDIT_AT ?? 0);
const edited = (marker) => original.slice(0, editAt) + `console.log("${marker}");\n` + original.slice(editAt);
const outDir = path.join(root, "out", "rolldown");

const write = (text) => {
  fs.writeFileSync(file + ".bench-tmp", text);
  fs.renameSync(file + ".bench-tmp", file);
};

const input = {
  input: path.join(root, entry), cwd: root, platform: "browser", logLevel: "silent",
  transform: { define: { "process.env.NODE_ENV": '"production"' } },
};
const output = { dir: outDir, format: "es", sourcemap: false, minify: flags.includes("--minify"), entryFileNames: "[name].js" };

if (mode === "once") {
  const bundle = await rolldown(input);
  try { await bundle.write(output); } finally { await bundle.close(); }
  process.exit(0);
}

// The edited module is in a package; the watcher is told to leave nothing out.
const watcher = watch({ ...input, output, watch: { exclude: [] } });
let waiting = null;
const ended = () => new Promise((resolve, reject) => { waiting = { resolve, reject }; });
watcher.on("event", (e) => {
  if (e.code === "BUNDLE_END") e.result?.close?.();
  if (!waiting) return;
  if (e.code === "BUNDLE_END") { const w = waiting; waiting = null; w.resolve(e.duration); }
  else if (e.code === "ERROR") { const w = waiting; waiting = null; w.reject(e.error); }
});
let t = performance.now();
await ended();
const first = performance.now() - t;
process.stdout.write("FIRST\n");
const rebuilds = [], own = [];
let missing = 0;
for (let i = 0; i < Number(edits); i++) {
  await new Promise((r) => setTimeout(r, 200));
  const marker = `rolldown edit ${i} ${Date.now()}`;
  const done = ended();
  t = performance.now();
  write(edited(marker));
  const timeout = setTimeout(() => { if (waiting) waiting.reject(new Error("rolldown never rebuilt after the edit")); }, 30000);
  own.push(await done);
  clearTimeout(timeout);
  rebuilds.push(performance.now() - t);
  const out = fs.readdirSync(outDir).filter((f) => f.endsWith(".js")).map((f) => fs.readFileSync(path.join(outDir, f), "utf8")).join("\n");
  if (!out.includes(marker)) missing++;
}
write(original);
await watcher.close();
console.log(JSON.stringify({ first, rebuilds, own, missing }));
process.exit(0);
