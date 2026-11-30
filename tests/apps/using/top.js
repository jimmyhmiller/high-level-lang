// A module's own top-level `using`: at esnext esbuild keeps it where the bundle's top level is.
import { log, res } from "./res.js";
using top = res("top");
log.push("top " + top.name);
queueMicrotask(() => console.log(log.join("\n")));
