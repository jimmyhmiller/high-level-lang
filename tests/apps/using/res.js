// Resources that log when they are disposed, and ones that fail.
export const log = [];
export const res = (name, fail) => ({
  name,
  [Symbol.dispose]() {
    log.push("dispose " + name);
    if (fail) throw new Error("dispose " + name);
  },
});
export const ares = (name, fail) => ({
  name,
  async [Symbol.asyncDispose]() {
    await null;
    log.push("async dispose " + name);
    if (fail) throw new Error("async dispose " + name);
  },
});
