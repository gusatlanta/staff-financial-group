/* node js/hire-results-state.test.js
   Fixture: the public search can answer warming:true with an empty list. */
var assert = require("assert");
var state = require("./hire-results-state.js");

var warming = { ok: true, results: [], total: 0, page: 1, pages: 1, warming: true };

assert.strictEqual(state.outcome(warming, 0), "loading");
assert.strictEqual(state.outcome(warming, 3000), "loading");
assert.strictEqual(state.outcome(warming, 59000), "loading");
assert.strictEqual(state.outcome(warming, 60000), "busy");
assert.notStrictEqual(state.outcome(warming, 0), "empty");

assert.strictEqual(state.outcome({ ok: true, results: [], total: 0 }, 0), "empty");
assert.strictEqual(state.outcome({ ok: true, results: [{ title: "Staff Accountant" }], total: 1 }, 0), "results");
assert.strictEqual(state.outcome(null, 0), "error");
assert.strictEqual(state.WARM_EVERY_MS, 3000);
assert.strictEqual(state.WARM_LIMIT_MS, 60000);

console.log("ALL PASSED");
