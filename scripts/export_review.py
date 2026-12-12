"""Writes docs/RULES_REVIEW.md: every example use case with its answers, reasons, tier,
control gaps and decision, in one readable file for reviewing the judgments.

Run after editing the rules:  python scripts/export_review.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))
from engine import LEVEL_NAME, evaluate_use_case, load_rules  # noqa: E402

rules = load_rules()
qs = {q["id"]: q for q in rules["questions"]}
status_label = {s["key"]: s["label"] for s in rules["method"]["statuses"]}
L = [f"# Rules review: {rules['meta']['name']} v{rules['meta']['version']}", "",
     rules["meta"]["disclaimer"], "",
     "Every rating, rationale, control gap and readiness decision in the worked example, generated from",
     "rules/rules.json. To change a judgment, edit that file, then run scripts/build_web.py and this script.", "",
     "## Summary of use cases", "",
     "| ID | Use case | Impact | Complexity | Reliance | Likelihood | Tier | Controls met | Readiness |",
     "|---|---|---|---|---|---|---|---|---|"]
evals = {uc["id"]: evaluate_use_case(uc, rules) for uc in rules["use_cases"]}
for uc in rules["use_cases"]:
    r, d = evals[uc["id"]]["result"], evals[uc["id"]]["decision"]
    if not r.get("is_ai"):
        L.append(f"| {uc['id']} | {uc['name']} | n/a | n/a | n/a | n/a | Not AI | n/a | Out of scope |")
        continue
    dm = r["dimensions"]
    L.append(f"| {uc['id']} | {uc['name']} | {LEVEL_NAME[dm['impact']['level']]} ({dm['impact']['average']:.2f}) | "
             f"{LEVEL_NAME[dm['complexity']['level']]} ({dm['complexity']['average']:.2f}) | "
             f"{LEVEL_NAME[dm['reliance']['level']]} ({dm['reliance']['average']:.2f}) | "
             f"{LEVEL_NAME[r['likelihood']['level']]} | **{r['tier']}** | {d['in_place']} / {len(d['required'])} | {d['label']} |")

L += ["", "## Method", "", rules["method"]["summary"], ""] + [f"- {s}" for s in rules["method"]["steps"]]

for uc in rules["use_cases"]:
    r, d = evals[uc["id"]]["result"], evals[uc["id"]]["decision"]
    L += ["", "---", "", f"## {uc['id']}: {uc['name']}", "", uc["description"], "",
          f"*Owner:* {uc['owner']} · *Stage:* {uc['lifecycle']} · *Users:* {uc['users']} · *Category:* {uc['category']}", ""]
    if not r.get("is_ai"):
        L += [f"**Not AI.** {uc['rationale'].get('P1', '')}"]
        continue
    profile = []
    for pq in rules["profile_questions"]:
        opt = next(o for o in pq["options"] if o["key"] == uc["answers"][pq["id"]])
        profile.append(f"{pq['id']}: {opt['label']}")
    L += ["**Profile:** " + " · ".join(profile), "",
          "| Factor | Question | Answer | Rating | Rationale |", "|---|---|---|---|---|"]
    for qid, q in qs.items():
        if q.get("derived_from"):
            continue
        v = uc["answers"][qid]
        label = next(o["label"] for o in q["options"] if o["value"] == v)
        L.append(f"| {qid} | {q['text']} | {label} | {LEVEL_NAME[v]} | {uc['rationale'].get(qid, '')} |")
    dm = r["dimensions"]
    L += ["", f"**Result:** Impact {LEVEL_NAME[dm['impact']['level']]}{' (override)' if dm['impact']['override'] else ''}, "
              f"complexity {LEVEL_NAME[dm['complexity']['level']]}, reliance {LEVEL_NAME[dm['reliance']['level']]}. "
              f"Likelihood {LEVEL_NAME[r['likelihood']['level']]}. Tier **{r['tier']}**. "
              f"Controls met {d['in_place']} / {len(d['required'])}. Readiness **{d['label']}**.", ""]
    if d["gaps"]:
        L += ["| Gap | Status | Blocking | Note |", "|---|---|---|---|"]
        for g in d["gaps"]:
            c = uc["controls"].get(g["id"], {})
            L.append(f"| {g['id']} {g['title']} | {status_label.get(c.get('status', 'missing'))} | "
                     f"{'Yes' if g['blocking'] else 'No'} | {c.get('note', '')} |")
    L += ["", f"**Conclusion:** {uc['summary']}"]

L += ["", "---", "", "## Control library", "", "| ID | Control | Required from | Only if | Blocking from | Source |",
      "|---|---|---|---|---|---|"]
for c in rules["controls"]:
    L.append(f"| {c['id']} | {c['title']} | {c['min_tier']} | {', '.join(rules['flags'][w] for w in c['when']) or 'Always'} | "
             f"{c['blocking_from'] or 'Never'} | {c['refs']} |")

out = ROOT / "docs" / "RULES_REVIEW.md"
out.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"{out.relative_to(ROOT)} written")
