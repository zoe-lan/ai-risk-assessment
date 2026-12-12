/* Scoring engine - JavaScript twin of app/engine.py.
   Both read the same rules/rules.json; tests/test_parity.py checks they agree. */
(function (root) {
  const TIERS = ["Low", "Medium", "High"];
  const LEVEL = { 1: "Low", 2: "Medium", 3: "High" };

  function band(v, rules) {
    const r = rules.method.rounding;
    return v >= r.high_from ? 3 : v >= r.medium_from ? 2 : 1;
  }
  function profileOption(rules, qid, key) {
    const q = rules.profile_questions.find(x => x.id === qid);
    return q ? q.options.find(o => o.key === key) || null : null;
  }
  function tierRank(t) { return TIERS.indexOf(t); }
  function round2(x) { return Math.round(x * 100) / 100; }
  function optionLabel(q, v) { const o = q.options.find(o => o.value === v); return o ? o.label : String(v); }

  function assess(answers, rules) {
    const p1 = profileOption(rules, "P1", answers.P1);
    if (!p1) return { complete: false, missing: ["P1"] };
    if (p1.not_ai) return { complete: true, is_ai: false };

    const flags = [];
    for (const qid of ["P1", "P2", "P3"]) {
      const o = profileOption(rules, qid, answers[qid]);
      if (o && o.flag && !flags.includes(o.flag)) flags.push(o.flag);
    }
    const values = Object.assign({}, answers, { C1: p1.c1 });
    const missing = rules.questions.filter(q => values[q.id] === undefined || values[q.id] === null || values[q.id] === "").map(q => q.id);
    for (const qid of ["P2", "P3"]) if (!answers[qid]) missing.push(qid);
    if (missing.length) return { complete: false, missing };

    for (const [name, rule] of Object.entries(rules.derived_flags)) {
      if (Number(values[rule.question]) >= rule.min && !flags.includes(name)) flags.push(name);
    }

    const dims = {};
    for (const d of rules.dimensions) {
      const scores = rules.questions.filter(q => q.dimension === d.id).map(q => Number(values[q.id]));
      const avg = scores.reduce((a, b) => a + b, 0) / scores.length;
      dims[d.id] = { average: round2(avg), level: band(avg, rules), override: false };
    }
    const ov = rules.method.override;
    if (Object.entries(ov.if_all).every(([k, v]) => Number(values[k]) === v) && dims.impact.level < ov.set_impact) {
      dims.impact.level = ov.set_impact;
      dims.impact.override = true;
    }
    const likAvg = (dims.complexity.level + dims.reliance.level) / 2;
    const likelihood = band(likAvg, rules);
    const tier = rules.method.matrix[String(dims.impact.level)][String(likelihood)];
    const drivers = rules.questions.filter(q => Number(values[q.id]) === 3)
      .map(q => ({ id: q.id, dimension: q.dimension, text: q.text, answer: optionLabel(q, 3) }));
    return { complete: true, is_ai: true, flags, dimensions: dims, likelihood: { average: likAvg, level: likelihood }, tier, drivers };
  }

  function requiredControls(result, rules) {
    if (!result.complete || !result.is_ai) return [];
    const rank = tierRank(result.tier);
    return rules.controls
      .filter(c => tierRank(c.min_tier) <= rank && c.when.every(w => result.flags.includes(w)))
      .map(c => Object.assign({}, c, { blocking: c.blocking_from !== null && tierRank(c.blocking_from) <= rank }));
  }

  function decide(result, statuses, rules) {
    const req = requiredControls(result, rules);
    if (!req.length) return { key: null, required: [], gaps: [], blocking_gaps: [], coverage: null };
    const gaps = req.filter(c => ((statuses[c.id] || {}).status) !== "in_place");
    const blocking = gaps.filter(c => c.blocking);
    const key = !gaps.length ? "ready" : !blocking.length ? "conditions" : "not_ready";
    const inPlace = req.length - gaps.length;
    return {
      key, label: rules.method.decisions[key].label, residual: rules.method.decisions[key].residual,
      required: req, gaps, blocking_gaps: blocking, in_place: inPlace,
      coverage: Math.round(100 * inPlace / req.length)
    };
  }

  function evaluateUseCase(uc, rules) {
    const result = assess(uc.answers, rules);
    return { result, decision: decide(result, uc.controls || {}, rules) };
  }

  const api = { TIERS, LEVEL, band, assess, requiredControls, decide, evaluateUseCase, tierRank };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.Engine = api;
})(typeof window !== "undefined" ? window : this);
