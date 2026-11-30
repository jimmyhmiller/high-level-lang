var __create = Object.create;
var __defProp = Object.defineProperty;
var __defProps = Object.defineProperties;
var __getOwnPropDesc = Object.getOwnPropertyDescriptor;
var __getOwnPropDescs = Object.getOwnPropertyDescriptors;
var __getOwnPropNames = Object.getOwnPropertyNames;
var __getOwnPropSymbols = Object.getOwnPropertySymbols;
var __getProtoOf = Object.getPrototypeOf;
var __hasOwnProp = Object.prototype.hasOwnProperty;
var __propIsEnum = Object.prototype.propertyIsEnumerable;
var __knownSymbol = (name, symbol) => (symbol = Symbol[name]) ? symbol : Symbol.for("Symbol." + name);
var __typeError = (msg) => { throw TypeError(msg); };
var __pow = Math.pow;
var __defNormalProp = (obj, key, value) => key in obj ? __defProp(obj, key, { enumerable: true, configurable: true, writable: true, value }) : obj[key] = value;
var __spreadValues = (a, b) => {
  for (var prop in b || (b = {}))
    if (__hasOwnProp.call(b, prop))
      __defNormalProp(a, prop, b[prop]);
  if (__getOwnPropSymbols)
    for (var prop of __getOwnPropSymbols(b)) {
      if (__propIsEnum.call(b, prop))
        __defNormalProp(a, prop, b[prop]);
    }
  return a;
};
var __spreadProps = (a, b) => __defProps(a, __getOwnPropDescs(b));
var __require = /* @__PURE__ */ ((x) => typeof require !== "undefined" ? require : typeof Proxy !== "undefined" ? new Proxy(x, {
  get: (a, b) => (typeof require !== "undefined" ? require : a)[b]
}) : x)(function(x) {
  if (typeof require !== "undefined") return require.apply(this, arguments);
  throw Error('Dynamic require of "' + x + '" is not supported');
});
// What loads an outside module for ES module output that Node runs: Node's own `require`, for the
// chunk at `url` (its `import.meta.url`), as the bundled CommonJS that requires a package Node loads
// would have it. Made when called: the runtime is also a script's, where there is no `process`.
var __nodeRequire = (url) => process.getBuiltinModule("module").createRequire(url);
var __objRest = (source, exclude) => {
  var target = {};
  for (var prop in source)
    if (__hasOwnProp.call(source, prop) && exclude.indexOf(prop) < 0)
      target[prop] = source[prop];
  if (source != null && __getOwnPropSymbols)
    for (var prop of __getOwnPropSymbols(source)) {
      if (exclude.indexOf(prop) < 0 && __propIsEnum.call(source, prop))
        target[prop] = source[prop];
    }
  return target;
};
var __esm = (fn, res, err) => function __init() {
  if (err) throw err[0];
  try {
    return fn && (res = (0, fn[__getOwnPropNames(fn)[0]])(fn = 0)), res;
  } catch (e) {
    throw err = [e], e;
  }
};
var __esmMin = (fn, res, err) => () => {
  if (err) throw err[0];
  try {
    return fn && (res = fn(fn = 0)), res;
  } catch (e) {
    throw err = [e], e;
  }
};
// Async evaluation records model pending dependencies and async parents. Synchronous parents
// execute in DFS completion order in the same completion job, before their queued microtasks.
var __esmAsyncOrder = 0;
var __esmAsyncRoot = (record) => {
  while (record.cycle !== record) record = record.cycle;
  return record;
};
var __esmAsyncPush = (queue, record) => {
  var at = queue.length;
  queue.push(record);
  while (at > 0) {
    var parent = (at - 1) >> 1;
    if (queue[parent].order < record.order) break;
    queue[at] = queue[parent];
    at = parent;
  }
  queue[at] = record;
};
var __esmAsyncPop = (queue) => {
  var first = queue[0], last = queue.pop();
  if (queue.length) {
    var at = 0;
    while (2 * at + 1 < queue.length) {
      var child = 2 * at + 1;
      if (child + 1 < queue.length && queue[child + 1].order < queue[child].order) child++;
      if (last.order < queue[child].order) break;
      queue[at] = queue[child];
      at = child;
    }
    queue[at] = last;
  }
  return first;
};
var __esmAsyncFail = (record, reason) => {
  var queue = [record];
  while (queue.length) {
    var current = queue.pop();
    if (current.state === 3 || current.state === 2) continue;
    current.state = 3;
    current.error = [reason];
    if (current.reject) current.reject(reason);
    current.resolve = current.reject = current.promise = current.body = 0;
    for (var parent of current.parents) queue.push(parent);
    current.parents = [];
  }
};
var __esmAsyncDone = (record, queue) => {
  if (record.state === 3) return;
  record.state = 2;
  if (record.resolve) record.resolve();
  record.resolve = record.reject = record.promise = 0;
  var parents = record.parents;
  record.parents = [];
  for (var parent of parents) {
    if (parent.state === 1 && --parent.pending === 0) __esmAsyncPush(queue, parent);
  }
};
var __esmAsyncDrain = (queue) => {
  while (queue.length) {
    let record = __esmAsyncPop(queue);
    if (record.state !== 1) continue;
    try {
      var body = record.body;
      record.body = 0;
      var result = body();
      if (result && typeof result.then === "function")
        result.then(() => __esmAsyncComplete(record), (reason) => __esmAsyncFail(record, reason));
      else __esmAsyncDone(record, queue);
    } catch (reason) { __esmAsyncFail(record, reason); }
  }
};
var __esmAsyncComplete = (record) => {
  var queue = [];
  __esmAsyncDone(record, queue);
  __esmAsyncDrain(queue);
};
var __esmAsyncResult = (record, path) => {
  var root = __esmAsyncRoot(record);
  if (root.error) throw root.error[0];
  if (root !== record && root.state !== 2 && !(path && path.includes(root))) record = root;
  if (record.error) throw record.error[0];
  if (record.state === 2) return;
  if (path) return record;
  return record.promise || (record.promise = new Promise((resolve, reject) => {
    record.resolve = resolve;
    record.reject = reject;
  }));
};
var __esmAsync = (dependencies, body, record) => function init(path) {
  if (!record) {
    record = { state: 0, parents: [], pending: 0, body };
    body = 0;
  }
  record.cycle || (record.cycle = record);
  if (record.state === 1 && path && path.includes(record)) {
    var root = __esmAsyncRoot(record);
    var start = path.indexOf(root);
    if (start < 0) start = path.indexOf(record);
    for (var member of path.slice(start)) member.cycle = root;
    return;
  }
  if (record.state === 0) {
    record.state = 1;
    try {
      var start = dependencies;
      dependencies = 0;
      var pending = start((path || []).concat(record));
      record.order = __esmAsyncOrder++;
      for (var dependency of pending) {
        if (dependency) {
          record.pending++;
          dependency.parents.push(record);
        }
      }
      if (!record.pending) {
        var queue = [];
        __esmAsyncPush(queue, record);
        __esmAsyncDrain(queue);
      }
    } catch (reason) { __esmAsyncFail(record, reason); }
  }
  return __esmAsyncResult(record, path);
};
var __commonJS = (cb, mod) => function __require() {
  try {
    return mod || (0, cb[__getOwnPropNames(cb)[0]])((mod = { exports: {} }).exports, mod), mod.exports;
  } catch (e) {
    throw mod = 0, e;
  }
};
var __commonJSMin = (cb, mod) => () => {
  try {
    return mod || cb((mod = { exports: {} }).exports, mod), mod.exports;
  } catch (e) {
    throw mod = 0, e;
  }
};
var __export = (target, all) => {
  for (var name in all)
    __defProp(target, name, { get: all[name], enumerable: true });
};
var __copyProps = (to, from, except, desc) => {
  if (from && typeof from === "object" || typeof from === "function") {
    for (let key of __getOwnPropNames(from))
      if (!__hasOwnProp.call(to, key) && key !== except)
        __defProp(to, key, { get: () => from[key], enumerable: !(desc = __getOwnPropDesc(from, key)) || desc.enumerable });
  }
  return to;
};
var __reExport = (target, mod, secondTarget) => (__copyProps(target, mod, "default"), secondTarget && __copyProps(secondTarget, mod, "default"));
var __toESM = (mod, isNodeMode, target) => (target = mod != null ? __create(__getProtoOf(mod)) : {}, __copyProps(
  isNodeMode || !mod || !mod.__esModule ? __defProp(target, "default", { value: mod, enumerable: true }) : target,
  mod
));
var __toCommonJS = (mod) => __copyProps(__defProp({}, "__esModule", { value: true }), mod);
var __decorateClass = (decorators, target, key, kind) => {
  var result = kind > 1 ? void 0 : kind ? __getOwnPropDesc(target, key) : target;
  for (var i = decorators.length - 1, decorator; i >= 0; i--)
    if (decorator = decorators[i])
      result = (kind ? decorator(target, key, result) : decorator(result)) || result;
  if (kind && result) __defProp(target, key, result);
  return result;
};
var __decorateParam = (index, decorator) => (target, key) => decorator(target, key, index);
var __publicField = (obj, key, value) => __defNormalProp(obj, typeof key !== "symbol" ? key + "" : key, value);
var __accessCheck = (obj, member, msg) => member.has(obj) || __typeError("Cannot " + msg);
var __privateIn = (member, obj) => Object(obj) !== obj ? __typeError('Cannot use the "in" operator on this value') : member.has(obj);
var __privateGet = (obj, member, getter) => (__accessCheck(obj, member, "read from private field"), getter ? getter.call(obj) : member.get(obj));
var __privateAdd = (obj, member, value) => member.has(obj) ? __typeError("Cannot add the same private member more than once") : member instanceof WeakSet ? member.add(obj) : member.set(obj, value);
var __privateSet = (obj, member, value, setter) => (__accessCheck(obj, member, "write to private field"), setter ? setter.call(obj, value) : member.set(obj, value), value);
var __privateMethod = (obj, member, method) => (__accessCheck(obj, member, "access private method"), method);
var __privateWrapper = (obj, member, setter, getter) => ({
  set _(value) { __privateSet(obj, member, value, setter); },
  get _() { return __privateGet(obj, member, getter); }
});
var __async = (__this, __arguments, generator) => {
  return new Promise((resolve, reject) => {
    var fulfilled = (value) => {
      try {
        step(generator.next(value));
      } catch (e) {
        reject(e);
      }
    };
    var rejected = (value) => {
      try {
        step(generator.throw(value));
      } catch (e) {
        reject(e);
      }
    };
    var step = (x) => x.done ? resolve(x.value) : Promise.resolve(x.value).then(fulfilled, rejected);
    step((generator = generator.apply(__this, __arguments)).next());
  });
};
var __await = function(promise, isYieldStar) {
  this[0] = promise;
  this[1] = isYieldStar;
};
var __asyncGenerator = (__this, __arguments, generator) => {
  var resume = (k, v, yes, no) => {
    try {
      var x = generator[k](v), isAwait = (v = x.value) instanceof __await, done = x.done;
      Promise.resolve(isAwait ? v[0] : v).then((y) => isAwait ? resume(k === "return" ? k : "next", v[1] ? { done: y.done, value: y.value } : y, yes, no) : yes({ value: y, done })).catch((e) => resume("throw", e, yes, no));
    } catch (e) {
      no(e);
    }
  }, method = (k, call, wait, clear) => it[k] = (x) => (call = new Promise((yes, no, run) => (run = () => resume(k, x, yes, no), q ? q.then(run) : run())), clear = () => q === wait && (q = 0), q = wait = call.then(clear, clear), call), q, it = {};
  return generator = generator.apply(__this, __arguments), it[__knownSymbol("asyncIterator")] = () => it, method("next"), method("throw"), method("return"), it;
};
var __yieldStar = (value) => {
  var obj = value[__knownSymbol("asyncIterator")], isAwait = false, method, it = {};
  if (obj == null) {
    obj = value[__knownSymbol("iterator")]();
    method = (k) => it[k] = (x) => obj[k](x);
  } else {
    obj = obj.call(value);
    method = (k) => it[k] = (v) => {
      if (isAwait) {
        isAwait = false;
        if (k === "throw") throw v;
        return v;
      }
      isAwait = true;
      return { done: false, value: new __await(new Promise((resolve) => {
        var x = obj[k](v);
        if (!(x instanceof Object)) __typeError("Object expected");
        resolve(x);
      }), 1) };
    };
  }
  return it[__knownSymbol("iterator")] = () => it, method("next"), "throw" in obj ? method("throw") : it.throw = (x) => { throw x; }, "return" in obj && method("return"), it;
};
var __forAwait = (obj, it, method) => (it = obj[__knownSymbol("asyncIterator")]) ? it.call(obj) : (obj = obj[__knownSymbol("iterator")](), it = {}, method = (key, fn) => (fn = obj[key]) && (it[key] = (arg) => new Promise((yes, no, done) => (arg = fn.call(obj, arg), done = arg.done, Promise.resolve(arg.value).then((value) => yes({ value, done }), no)))), method("next"), method("return"), it);

// `using` and `await using` declarations, lowered: what a declaration adds to its scope's stack, and
// what disposes the stack when the scope ends.
var __using = (stack, value, async) => {
  if (value != null) {
    if (typeof value !== "object" && typeof value !== "function") __typeError("Object expected");
    var dispose, inner;
    if (async) dispose = value[__knownSymbol("asyncDispose")];
    if (dispose === void 0) {
      dispose = value[__knownSymbol("dispose")];
      if (async) inner = dispose;
    }
    if (typeof dispose !== "function") __typeError("Object not disposable");
    if (inner) dispose = function() {
      try {
        inner.call(this);
      } catch (e) {
        return Promise.reject(e);
      }
    };
    stack.push([async, dispose, value]);
  } else if (async) {
    stack.push([async]);
  }
  return value;
};
var __callDispose = (stack, error, hasError) => {
  var E = typeof SuppressedError === "function" ? SuppressedError : function(e, s, m, _) {
    return _ = Error(m), _.name = "SuppressedError", _.error = e, _.suppressed = s, _;
  };
  var fail = (e) => error = hasError ? new E(e, error, "An error was suppressed during disposal") : (hasError = true, e);
  var next = (it) => {
    while (it = stack.pop()) {
      try {
        var result = it[1] && it[1].call(it[2]);
        if (it[0]) return Promise.resolve(result).then(next, (e) => (fail(e), next()));
      } catch (e) {
        fail(e);
      }
    }
    if (hasError) throw error;
  };
  return next();
};

// A dynamic boundary waits for its stylesheet before evaluating any of its JavaScript. Failed
// loads are removed so a later navigation can retry; overlapping imports share one request.
var __cssLoads = new Map();
var __loadCSS = (url) => {
  if (typeof document === "undefined") return Promise.resolve();
  var pending = __cssLoads.get(url);
  if (pending) return pending;
  pending = new Promise((resolve, reject) => {
    var link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = url;
    link.onload = () => { link.onload = link.onerror = null; resolve(); };
    link.onerror = () => {
      link.remove();
      __cssLoads.delete(url);
      reject(new Error("Could not load stylesheet " + url));
    };
    document.head.appendChild(link);
  });
  __cssLoads.set(url, pending);
  return pending;
};
