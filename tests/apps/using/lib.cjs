// A CommonJS module: its own top level is a function's body in the bundle.
const { res, log } = require("./res.js");
using held = res("cjs top");
log.push("cjs body " + held.name);
module.exports = { done: true };
