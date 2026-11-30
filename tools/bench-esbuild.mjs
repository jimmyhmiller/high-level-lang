// esbuild's own incremental builds, for tools/bench.py. Prints JSON on its last line.
//   rebuild: a context's first build, then ctx.rebuild() after each edit to one module, each timed in
//            the process (the build's own time: nothing to notice, the call says when)
//   watch:   ctx.watch(): the first build, then after each edit, from the edit's write until the
//            output file has it (esbuild noticing the edit included)
//   Both print FIRST when the first build is written.
//   usage: node bench-esbuild.mjs ESBUILD-PACKAGE-DIR ROOT ENTRY MODULE EDITS [--minify] [--watch]
import { createRequire } from "module";
import fs from "fs";
import path from "path";

const [pkg, root, entry, module, edits, ...flags] = process.argv.slice(2);
const esbuild = createRequire(path.join(pkg, "package.json"))(pkg);
const file = path.join(root, module);
const original = fs.readFileSync(file, "utf8");
// Where bench.py puts each edit's new statement (BENCH_EDIT_AT, the top when unset).
const editAt = Number(process.env.BENCH_EDIT_AT ?? 0);
const edited = (marker) => original.slice(0, editAt) + `console.log("${marker}");\n` + original.slice(editAt);
const outfile = path.join(root, "out", "esbuild.js");

const write = (text) => {
  fs.writeFileSync(file + ".bench-tmp", text);
  fs.renameSync(file + ".bench-tmp", file);
};
const has = (marker) => { try { return fs.readFileSync(outfile, "utf8").includes(marker); } catch { return false; } };
const until = async (marker, what) => {
  const deadline = Date.now() + 30000;
  while (!has(marker)) {
    if (Date.now() > deadline) throw new Error(`esbuild's watch never wrote ${what}`);
    await new Promise((r) => setTimeout(r, 1));
  }
};

const ctx = await esbuild.context({
  entryPoints: [path.join(root, entry)],
  bundle: true,
  outfile,
  minify: flags.includes("--minify"),
  logLevel: "silent",
  absWorkingDir: root,
});
const rebuilds = [];
let first, t;
if (flags.includes("--watch")) {
  fs.rmSync(outfile, { force: true });
  t = performance.now();
  await ctx.watch();
  await until("", "its first build");
  first = performance.now() - t;
  process.stdout.write("FIRST\n");
  for (let i = 0; i < Number(edits); i++) {
    await new Promise((r) => setTimeout(r, 200));
    const marker = `esbuild edit ${i} ${Date.now()}`;
    t = performance.now();
    write(edited(marker));
    await until(marker, "the edit");
    rebuilds.push(performance.now() - t);
  }
} else {
  t = performance.now();
  await ctx.rebuild();
  first = performance.now() - t;
  process.stdout.write("FIRST\n");
  for (let i = 0; i < Number(edits); i++) {
    write(`console.log("esbuild edit ${i}");\n` + original);
    t = performance.now();
    await ctx.rebuild();
    rebuilds.push(performance.now() - t);
  }
}
write(original);
await ctx.dispose();
console.log(JSON.stringify({ first, rebuilds }));
