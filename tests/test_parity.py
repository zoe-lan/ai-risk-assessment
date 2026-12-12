"""Checks that the Python engine (Streamlit) and the JavaScript engine (web) agree.

Runs every example use case plus 500 random answer sets through both engines.
Usage:  python tests/test_parity.py      (needs Node.js)
"""

import json
import random
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
from engine import assess, decide, load_rules  # noqa: E402

NODE_RUNNER = """
const E = require(process.argv[1]);
const fs = require('fs');
const rules = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const cases = JSON.parse(fs.readFileSync(0, 'utf8'));
const out = cases.map(c => { const r = E.assess(c.answers, rules); const d = E.decide(r, c.controls, rules);
  return summarise(r, d); });
function summarise(r, d) {
  if (!r.complete || !r.is_ai) return { complete: r.complete, is_ai: r.is_ai ?? null };
  return { complete: true, is_ai: true, tier: r.tier, flags: [...r.flags].sort(),
    levels: ['impact','complexity','reliance'].map(k => r.dimensions[k].level),
    averages: ['impact','complexity','reliance'].map(k => r.dimensions[k].average),
    override: r.dimensions.impact.override, likelihood: r.likelihood.level,
    required: d.required.map(c => c.id), blocking: d.blocking_gaps.map(c => c.id), decision: d.key };
}
process.stdout.write(JSON.stringify(out));
"""


def summarise(r, d):
    if not r.get("complete") or not r.get("is_ai"):
        return {"complete": r.get("complete"), "is_ai": r.get("is_ai")}
    keys = ["impact", "complexity", "reliance"]
    return {"complete": True, "is_ai": True, "tier": r["tier"], "flags": sorted(r["flags"]),
            "levels": [r["dimensions"][k]["level"] for k in keys],
            "averages": [r["dimensions"][k]["average"] for k in keys],
            "override": r["dimensions"]["impact"]["override"], "likelihood": r["likelihood"]["level"],
            "required": [c["id"] for c in d["required"]], "blocking": [c["id"] for c in d["blocking_gaps"]],
            "decision": d["key"]}


def random_case(rules, rng):
    ans = {"P1": rng.choice(["ml_simple", "ml_complex", "genai", "genai", "rules"]),
           "P2": rng.choice(["no", "yes"]),
           "P3": rng.choice(["in_house", "third_party_api", "embedded_vendor"])}
    for q in rules["questions"]:
        if not q.get("derived_from"):
            ans[q["id"]] = rng.choice([1, 2, 3])
    statuses = {c["id"]: {"status": rng.choice(["in_place", "in_place", "partial", "missing"])}
                for c in rules["controls"]}
    return {"answers": ans, "controls": statuses}


def main():
    rules = load_rules()
    rng = random.Random(42)
    cases = [{"answers": uc["answers"], "controls": uc["controls"]} for uc in rules["use_cases"]]
    cases += [random_case(rules, rng) for _ in range(500)]
    py = [summarise(r := assess(c["answers"], rules), decide(r, c["controls"], rules)) for c in cases]
    js = json.loads(subprocess.run(
        ["node", "-e", NODE_RUNNER, str(ROOT / "web" / "engine.js"), str(ROOT / "rules" / "rules.json")],
        input=json.dumps(cases), capture_output=True, text=True, check=True).stdout)
    mismatches = [i for i, (a, b) in enumerate(zip(py, js)) if a != b]
    tiers = {}
    for s in py:
        tiers[s.get("tier", "Not AI")] = tiers.get(s.get("tier", "Not AI"), 0) + 1
    print(f"{len(cases)} cases compared, {len(mismatches)} mismatches. Tier mix: {tiers}")
    for i in mismatches[:5]:
        print("PY", py[i], "\nJS", js[i])
    sys.exit(1 if mismatches else 0)


if __name__ == "__main__":
    main()
