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

  /* What a failed HTTP answer means.
     "off": 404. The 100X switch is off ({"ok":false,"error":"off"}) or the route is missing.
     "busy": 429. The search allows 30 calls per visitor per 10 minutes, so asking again now
     only uses more of them.
     "retry": no answer, or a 5xx. Worth asking again.
     "error": any other refusal, such as 400. Asking again gets the same answer. */
  function failure(status) {
    if (status === 404) return "off";
    if (status === 429) return "busy";
    if (!status || status >= 500) return "retry";
    return "error";
  }

  return {
    WARM_EVERY_MS: WARM_EVERY_MS,
    WARM_LIMIT_MS: WARM_LIMIT_MS,
    outcome: outcome,
    failure: failure
  };
});
