import { log, res } from "./res.js";

export function typed(): string {
  using held: { name: string } & Disposable = res("typed");
  return "typed " + held.name;
}
