"""Scoring engine for the AI Use Case Risk Assessment Tool.

All rules (questions, scoring method, controls, examples) live in rules/rules.json.
This module only applies them, so the Streamlit app and the web version stay in step:
the web version re-implements the same functions in JavaScript and
tests/test_parity.py checks that both give identical results.
"""

from __future__ import annotations

import json
from pathlib import Path
from statistics import mean

RULES_PATH = Path(__file__).resolve().parent.parent / "rules" / "rules.json"
TIER_ORDER = ["Low", "Medium", "High"]
LEVEL_NAME = {1: "Low", 2: "Medium", 3: "High"}


def load_rules(path: Path = RULES_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def band(value: float, rules: dict) -> int:
    """Turn an average score into a level 1-3, rounding half up."""
    r = rules["method"]["rounding"]
    if value >= r["high_from"]:
        return 3
    if value >= r["medium_from"]:
        return 2
    return 1


def _profile_option(rules: dict, qid: str, key: str | None) -> dict | None:
    for q in rules["profile_questions"]:
        if q["id"] == qid:
            for opt in q["options"]:
                if opt["key"] == key:
                    return opt
    return None


def tier_rank(tier: str) -> int:
    return TIER_ORDER.index(tier)


def assess(answers: dict, rules: dict) -> dict:
    """Score a use case. Returns ratings, tier, flags and the drivers behind them."""
    p1 = _profile_option(rules, "P1", answers.get("P1"))
    if p1 is None:
        return {"complete": False, "missing": ["P1"]}
    if p1.get("not_ai"):
        return {"complete": True, "is_ai": False}

    flags: list[str] = []
    for qid in ("P1", "P2", "P3"):
        opt = _profile_option(rules, qid, answers.get(qid))
        if opt and opt.get("flag") and opt["flag"] not in flags:
            flags.append(opt["flag"])

    values = dict(answers)
    values["C1"] = p1["c1"]

    missing = [q["id"] for q in rules["questions"] if values.get(q["id"]) in (None, "")]
    missing += [qid for qid in ("P2", "P3") if not answers.get(qid)]
    if missing:
        return {"complete": False, "missing": missing}

    for name, rule in rules["derived_flags"].items():
        if int(values[rule["question"]]) >= rule["min"] and name not in flags:
            flags.append(name)

    dims: dict[str, dict] = {}
    for d in rules["dimensions"]:
        qs = [q for q in rules["questions"] if q["dimension"] == d["id"]]
        scores = [int(values[q["id"]]) for q in qs]
        avg = mean(scores)
        dims[d["id"]] = {"average": round(avg, 2), "level": band(avg, rules), "override": False}

    ov = rules["method"]["override"]
    if all(int(values[k]) == v for k, v in ov["if_all"].items()) and dims["impact"]["level"] < ov["set_impact"]:
        dims["impact"]["level"] = ov["set_impact"]
        dims["impact"]["override"] = True

    lik_avg = (dims["complexity"]["level"] + dims["reliance"]["level"]) / 2
    likelihood = band(lik_avg, rules)
    tier = rules["method"]["matrix"][str(dims["impact"]["level"])][str(likelihood)]

    drivers = [
        {"id": q["id"], "dimension": q["dimension"], "text": q["text"],
         "answer": _option_label(q, int(values[q["id"]]))}
        for q in rules["questions"] if int(values[q["id"]]) == 3
    ]

    return {
        "complete": True,
        "is_ai": True,
        "flags": flags,
        "dimensions": dims,
        "likelihood": {"average": lik_avg, "level": likelihood},
        "tier": tier,
        "drivers": drivers,
    }


def _option_label(question: dict, value: int) -> str:
    for opt in question["options"]:
        if opt["value"] == value:
            return opt["label"]
    return str(value)


def required_controls(result: dict, rules: dict) -> list[dict]:
    """Controls that apply at this tier, given the use case's flags."""
    if not result.get("complete") or not result.get("is_ai"):
        return []
    rank = tier_rank(result["tier"])
    flags = set(result["flags"])
    out = []
    for c in rules["controls"]:
        if tier_rank(c["min_tier"]) <= rank and set(c["when"]).issubset(flags):
            blocking = c["blocking_from"] is not None and tier_rank(c["blocking_from"]) <= rank
            out.append({**c, "blocking": blocking})
    return out


def decide(result: dict, statuses: dict, rules: dict) -> dict:
    """Launch decision from the status of each required control."""
    req = required_controls(result, rules)
    if not req:
        return {"key": None, "required": [], "gaps": [], "blocking_gaps": [], "coverage": None}
    gaps = [c for c in req if statuses.get(c["id"], {}).get("status") != "in_place"]
    blocking = [c for c in gaps if c["blocking"]]
    if not gaps:
        key = "ready"
    elif not blocking:
        key = "conditions"
    else:
        key = "not_ready"
    in_place = len(req) - len(gaps)
    return {
        "key": key,
        "label": rules["method"]["decisions"][key]["label"],
        "residual": rules["method"]["decisions"][key]["residual"],
        "required": req,
        "gaps": gaps,
        "blocking_gaps": blocking,
        "in_place": in_place,
        "coverage": round(100 * in_place / len(req)),
    }


def evaluate_use_case(uc: dict, rules: dict) -> dict:
    result = assess(uc["answers"], rules)
    decision = decide(result, uc.get("controls", {}), rules)
    return {"result": result, "decision": decision}


if __name__ == "__main__":
    rules = load_rules()
    for uc in rules["use_cases"]:
        ev = evaluate_use_case(uc, rules)
        r, d = ev["result"], ev["decision"]
        if not r.get("is_ai"):
            print(f"{uc['id']:5} {uc['name'][:42]:42} NOT AI")
            continue
        dims = r["dimensions"]
        print(f"{uc['id']:5} {uc['name'][:42]:42} I={dims['impact']['level']} C={dims['complexity']['level']} "
              f"R={dims['reliance']['level']} L={r['likelihood']['level']} {r['tier']:6} "
              f"req={len(d['required']):2} gaps={len(d['gaps']):2} block={len(d['blocking_gaps']):2} -> {d['label']}")
