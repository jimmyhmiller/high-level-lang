import { log, res, ares } from "./res.js";
import cjs from "./lib.cjs";
import { typed } from "./typed.ts";

function order() {
  using a = res("a"), b = res("b");
  using nothing = null;
  {
    using c = res("c");
    log.push("block " + c.name);
  }
  log.push("body " + a.name + b.name);
  return "returned";
}

function thrown() {
  try {
    using a = res("a2", true);
    using b = res("b2", true);
    throw new Error("body");
  } catch (e) {
    log.push(`caught ${e.constructor.name}: ${e.message}; suppressed ${e.suppressed?.message}; inner ${e.error?.message}`);
  }
  try {
    using bad = 1;
  } catch (e) {
    log.push("not disposable: " + e.constructor.name);
  }
}

function loops() {
  for (using r of [res("l1"), res("l2")]) log.push("loop " + r.name);
  outer: for (const i of [1, 2]) {
    using r = res("break" + i);
    if (i === 1) continue outer;
    break outer;
  }
}

class Holder {
  static {
    using s = res("static");
    log.push("static block " + s.name);
  }
}

async function waits() {
  await using a = ares("aa"), b = res("sync in await");
  await using none = undefined;
  log.push("async body");
  for await (await using r of [ares("al1")]) log.push("async loop " + r.name);
  for (await using r of [ares("al2")]) log.push("await loop " + r.name);
  try {
    await using f = ares("af", true);
    throw new Error("async body");
  } catch (e) {
    log.push(`async caught ${e.constructor.name}: ${e.message}; suppressed ${e.suppressed?.message}`);
  }
}

log.push(order());
log.push(typed());
thrown();
loops();
log.push("cjs " + cjs.done + " " + (Holder ? "class" : ""));
waits().then(() => console.log(log.join("\n")));
