/* What the hire-talent results page should show for one search answer.
   A warming pool is not an empty search. A failed call is not empty either. */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.HireResults = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  var WARM_EVERY_MS = 3000;
  var WARM_LIMIT_MS = 60000;

  function outcome(data, elapsedMs) {
    var waited = typeof elapsedMs === "number" && isFinite(elapsedMs) ? elapsedMs : 0;
    if (data && data.warming === true) {
      return waited >= WARM_LIMIT_MS ? "busy" : "loading";
    }
    if (!data || data.ok !== true || !Array.isArray(data.results)) return "error";
    if (!data.results.length) return "empty";
    return "results";
  }

  return {
    WARM_EVERY_MS: WARM_EVERY_MS,
    WARM_LIMIT_MS: WARM_LIMIT_MS,
    outcome: outcome
  };
});
