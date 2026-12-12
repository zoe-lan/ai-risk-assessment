"""AI Use Case Risk Assessment - Streamlit version.

Run locally:  streamlit run app/streamlit_app.py
Rules live in rules/rules.json; scoring logic lives in app/engine.py.
"""

from __future__ import annotations

import html
from datetime import date

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from engine import LEVEL_NAME, assess, decide, evaluate_use_case, load_rules, required_controls

st.set_page_config(page_title="AI Use Case Risk Assessment", layout="wide")

RULES = load_rules()
TIER_COLOR = {"Low": "#0aac23", "Medium": "#fbb315", "High": "#dc3c3d"}
DECISION_STYLE = {"ready": ("success", "✓"), "conditions": ("warning", "!"), "not_ready": ("error", "✕")}
STATUS_KEYS = [s["key"] for s in RULES["method"]["statuses"]]
STATUS_LABEL = {s["key"]: s["label"] for s in RULES["method"]["statuses"]}
UC_BY_ID = {uc["id"]: uc for uc in RULES["use_cases"]}
NEW_ID = "NEW"


def tint(hex_color: str, amount: float = 0.22) -> str:
    """Blend a colour with white for heat map cell backgrounds."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    mix = lambda c: round(255 - (255 - c) * amount)
    return f"#{mix(r):02x}{mix(g):02x}{mix(b):02x}"


def md(text) -> str:
    """Make text safe inside a Markdown table cell."""
    return str(text or "").replace("|", "\\|").replace("\n", " ")


def ref_help(q: dict) -> str:
    return f"{q['help']} ({q['ref']})" if q["help"] and q["ref"] not in q["help"] else (q["help"] or q["ref"])


# ---------------------------------------------------------------- state

def blank_case() -> dict:
    return {"id": NEW_ID, "name": "New use case", "category": "Custom", "owner": "", "lifecycle": "Proposed",
            "users": "", "description": "", "answers": {}, "rationale": {}, "controls": {}, "summary": ""}


def load_case(case_id: str) -> None:
    src = blank_case() if case_id == NEW_ID else UC_BY_ID[case_id]
    st.session_state.case = {**src, "answers": dict(src["answers"]), "rationale": dict(src["rationale"]),
                             "controls": {k: dict(v) for k, v in src["controls"].items()}}
    st.session_state.loaded = case_id


options = ["PORTFOLIO"] + [uc["id"] for uc in RULES["use_cases"]] + [NEW_ID]
labels = {"PORTFOLIO": "Portfolio", NEW_ID: "New assessment",
          **{uc["id"]: f"{uc['id']}: {uc['name']}" for uc in RULES["use_cases"]}}

with st.sidebar:
    st.markdown(f"### {RULES['meta']['name']}")
    st.caption(f"Version {RULES['meta']['version']}. Illustrative data: {RULES['meta']['company']}.")
    choice = st.radio("View", options, format_func=lambda o: labels[o], key="choice")
    st.divider()
    st.caption(RULES["meta"]["disclaimer"])
    for s in RULES["meta"]["sources"]:
        st.caption(f"[{s['title']}]({s['url']})")

if choice != "PORTFOLIO" and st.session_state.get("loaded") != choice:
    load_case(choice)


# ---------------------------------------------------------------- portfolio

def portfolio_rows() -> list[dict]:
    rows = []
    for uc in RULES["use_cases"]:
        ev = evaluate_use_case(uc, RULES)
        r, d = ev["result"], ev["decision"]
        is_ai = r.get("is_ai")
        rows.append({
            "ID": uc["id"], "Use case": uc["name"], "Category": uc["category"],
            "Tier": r["tier"] if is_ai else "Not AI",
            "Readiness": d["label"] if is_ai else "Out of scope",
            "Controls met": f"{d['in_place']} / {len(d['required'])}" if is_ai else "–",
            "_impact": r["dimensions"]["impact"]["level"] if is_ai else None,
            "_lik": r["likelihood"]["level"] if is_ai else None,
            "_blocking": [g["area"] for g in d["blocking_gaps"]] if is_ai else [],
        })
    return rows


def heat_map(rows: list[dict]) -> go.Figure:
    fig = go.Figure()
    matrix = RULES["method"]["matrix"]
    for imp in (1, 2, 3):
        for lik in (1, 2, 3):
            tier = matrix[str(imp)][str(lik)]
            fig.add_shape(type="rect", x0=lik - 0.5, x1=lik + 0.5, y0=imp - 0.5, y1=imp + 0.5,
                          fillcolor=tint(TIER_COLOR[tier]), line=dict(color="#ffffff", width=3), layer="below")
            fig.add_annotation(x=lik + 0.44, y=imp + 0.42, text=tier, showarrow=False,
                               xanchor="right", yanchor="top", font=dict(size=12, color="#555555"))
    cells: dict[tuple, list] = {}
    for row in rows:
        if row["_impact"]:
            cells.setdefault((row["_impact"], row["_lik"]), []).append(row)
    xs, ys, text, hover, pos = [], [], [], [], []
    for (imp, lik), items in cells.items():
        for i, row in enumerate(items):
            xs.append(lik + (i - (len(items) - 1) / 2) * 0.26)
            ys.append(imp - 0.05)
            text.append(row["ID"])
            pos.append("bottom center" if i % 2 == 0 else "top center")
            hover.append(f"<b>{html.escape(row['ID'])}: {html.escape(row['Use case'])}</b><br>"
                         f"{row['Tier']} tier, {row['Readiness']}<br>Controls met: {row['Controls met']}")
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="markers+text", text=text, textposition=pos,
                             textfont=dict(size=12, color="#191919"),
                             marker=dict(size=22, color="#111111", line=dict(color="#ffffff", width=2)),
                             hovertext=hover, hoverinfo="text", showlegend=False))
    axis = dict(tickvals=[1, 2, 3], ticktext=["Low", "Medium", "High"], range=[0.5, 3.5],
                showgrid=False, zeroline=False, fixedrange=True)
    fig.update_layout(height=430, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="#ffffff",
                      xaxis=dict(title="Likelihood", **axis), yaxis=dict(title="Impact", **axis))
    return fig


def show_portfolio() -> None:
    rows = portfolio_rows()
    ai = [r for r in rows if r["Tier"] != "Not AI"]
    not_ready = [r for r in ai if r["Readiness"] == "Not ready"]
    st.title(f"{len(not_ready)} of {len(ai)} AI use cases are not ready for launch")
    areas: dict[str, int] = {}
    for r in ai:
        for a in r["_blocking"]:
            areas[a] = areas.get(a, 0) + 1
    top = [a.lower() for a, _ in sorted(areas.items(), key=lambda kv: -kv[1])[:3]]
    if top:
        st.caption("Main blockers: " + (", ".join(top[:-1]) + " and " + top[-1] if len(top) > 1 else top[0]) + ".")
    c = st.columns(5)
    c[0].metric("AI use cases", len(ai))
    c[1].metric("Excluded (not AI)", len(rows) - len(ai))
    c[2].metric("High tier", sum(r["Tier"] == "High" for r in ai))
    c[3].metric("Ready or conditional", len(ai) - len(not_ready))
    c[4].metric("Not ready", len(not_ready))
    left, right = st.columns([5, 7])
    with left:
        st.subheader("Risk heat map")
        st.plotly_chart(heat_map(rows), width="stretch", config={"displayModeBar": False})
        st.caption("Inherent risk tier by use case.")
    with right:
        st.subheader("AI inventory")
        df = pd.DataFrame(rows).drop(columns=["_impact", "_lik", "_blocking"])
        st.dataframe(df, hide_index=True, width="stretch")
        st.caption("Open a use case from the sidebar.")
    with st.expander("Methodology and control library"):
        show_method()


# ---------------------------------------------------------------- assessment

def radio_profile(case: dict, q: dict) -> None:
    keys = [o["key"] for o in q["options"]]
    names = {o["key"]: o["label"] for o in q["options"]}
    current = case["answers"].get(q["id"])
    picked = st.radio(f"**{q['id']}. {q['text']}**", keys, format_func=lambda k: names[k], horizontal=True,
                      index=keys.index(current) if current in keys else None,
                      key=f"{case['id']}_{q['id']}", help=ref_help(q))
    if picked:
        case["answers"][q["id"]] = picked


def radio_scored(case: dict, q: dict) -> None:
    names = {o["value"]: f"{LEVEL_NAME[o['value']]}: {o['label']}" for o in q["options"]}
    current = case["answers"].get(q["id"])
    picked = st.radio(f"**{q['id']}. {q['text']}**", [1, 2, 3], format_func=lambda v: names[v],
                      index=[1, 2, 3].index(current) if current in (1, 2, 3) else None,
                      key=f"{case['id']}_{q['id']}", help=ref_help(q))
    if picked:
        case["answers"][q["id"]] = picked
    case["rationale"][q["id"]] = st.text_input(
        "Rationale", value=case["rationale"].get(q["id"], ""), key=f"{case['id']}_{q['id']}_why",
        label_visibility="collapsed", placeholder="Rationale")


def show_result(result: dict, decision: dict | None) -> None:
    if not result.get("complete"):
        st.info("Open items: " + ", ".join(result.get("missing", [])) + ".")
        return
    if not result["is_ai"]:
        st.success("Not AI under MAS 1.3. Covered by standard technology risk controls.")
        return
    dims = result["dimensions"]
    st.markdown(f"#### Inherent risk tier: <span style='color:{TIER_COLOR[result['tier']]}'>■</span> "
                f"{result['tier']}", unsafe_allow_html=True)
    cells = [(k.title(), dims[k]["level"], dims[k]["average"]) for k in ("impact", "complexity", "reliance")]
    cells.append(("Likelihood", result["likelihood"]["level"], result["likelihood"]["average"]))
    st.markdown("| Dimension | Rating | Score |\n|---|---|---:|\n" +
                "\n".join(f"| {n} | {LEVEL_NAME[lv]} | {avg:.2f} |" for n, lv, avg in cells))
    if dims["impact"]["override"]:
        st.caption("Severity override applied: I1 and I4 both High.")
    if result["flags"]:
        st.caption("Control triggers: " + ", ".join(RULES["flags"][f] for f in result["flags"]) + ".")
    if decision and decision["key"]:
        kind, icon = DECISION_STYLE[decision["key"]]
        getattr(st, kind)(f"{icon} Launch readiness: **{decision['label']}**. {decision['residual']}  \n"
                          f"Controls met {decision['in_place']} / {len(decision['required'])}. "
                          f"Blocking gaps {len(decision['blocking_gaps'])}.")
    if result["drivers"]:
        st.markdown("**Key risk drivers**  \n" + "  \n".join(f"**{d['id']}** {d['answer']}" for d in result["drivers"]))


def show_assess() -> None:
    case = st.session_state.case
    if case["id"] == NEW_ID:
        st.title("New assessment")
        case["name"] = st.text_input("Use case", value=case["name"])
        case["description"] = st.text_area("Description", value=case["description"])
        c = st.columns(3)
        case["owner"] = c[0].text_input("Business owner", value=case["owner"])
        case["lifecycle"] = c[1].text_input("Stage", value=case["lifecycle"])
        case["users"] = c[2].text_input("Users and volume", value=case["users"])
    else:
        st.title(case["name"])
        st.write(case["description"])
        st.caption(f"{case['id']} · Owner: {case['owner']} · Stage: {case['lifecycle']} · "
                   f"Users: {case['users']} · Category: {case['category']}")
        st.markdown(f"**Conclusion:** {case['summary']}")

    tab_q, tab_c, tab_r = st.tabs(["Classification and risk scoring", "Control assessment", "Summary"])
    with tab_q:
        left, right = st.columns([3, 2], gap="large")
        with left:
            st.subheader("1. Classification")
            for q in RULES["profile_questions"]:
                if q["id"] != "P1" and case["answers"].get("P1") == "rules":
                    continue
                radio_profile(case, q)
            p1 = next((o for o in RULES["profile_questions"][0]["options"] if o["key"] == case["answers"].get("P1")), None)
            if p1 and p1.get("not_ai"):
                st.markdown(f"**Out of scope:** {case['rationale'].get('P1', 'Not AI under MAS 1.3.')}")
            elif not p1:
                st.info("Complete P1 to continue.")
            else:
                st.subheader("2. Risk scoring")
                for d in RULES["dimensions"]:
                    st.markdown(f"#### {d['name']}")
                    st.caption(f"{d['definition']} ({d['ref']})")
                    for q in RULES["questions"]:
                        if q["dimension"] != d["id"]:
                            continue
                        if q.get("derived_from"):
                            st.markdown(f"**{q['id']}. {q['text']}**  \n{LEVEL_NAME[p1['c1']]}. Set by P1: {p1['label']}")
                            continue
                        radio_scored(case, q)
        result = assess(case["answers"], RULES)
        with right:
            st.subheader("Result")
            show_result(result, decide(result, case["controls"], RULES))
    with tab_c:
        show_controls(case, result)
    with tab_r:
        show_report(case, result)


def show_controls(case: dict, result: dict) -> None:
    req = required_controls(result, RULES)
    if not req:
        st.info("No AI controls apply." if result.get("complete") else "Complete the risk scoring to see required controls.")
        return
    st.subheader("3. Control assessment")
    st.caption(next(t["description"] for t in RULES["method"]["tiers"] if t["name"] == result["tier"]))
    for c in req:
        cur = case["controls"].get(c["id"], {})
        cols = st.columns([1, 5, 2, 4])
        cols[0].markdown(f"**{c['id']}**" + ("<br><span style='color:#e4002b;font-weight:700'>Blocking</span>"
                                             if c["blocking"] else ""), unsafe_allow_html=True)
        cols[1].markdown(f"**{c['title']}**  \n{c['requirement']}  \n:gray[{c['refs']}]")
        status = cols[2].selectbox("Status", STATUS_KEYS, format_func=lambda k: STATUS_LABEL[k],
                                   index=STATUS_KEYS.index(cur.get("status", "missing")),
                                   key=f"{case['id']}_{c['id']}_status", label_visibility="collapsed")
        note = cols[3].text_input("Evidence or gap", value=cur.get("note", ""), key=f"{case['id']}_{c['id']}_note",
                                  label_visibility="collapsed", placeholder="Evidence or gap")
        case["controls"][c["id"]] = {"status": status, "note": note}
    d = decide(result, case["controls"], RULES)
    kind, icon = DECISION_STYLE[d["key"]]
    getattr(st, kind)(f"{icon} Launch readiness: **{d['label']}**. {d['residual']}  \n"
                      f"Required {len(d['required'])}. Met {d['in_place']}. Open {len(d['gaps'])}. "
                      f"Blocking {len(d['blocking_gaps'])}.")


def report_markdown(case: dict, result: dict) -> str:
    L = [f"# {md(case['name'])}", "", "| Item | Detail |", "|---|---|",
         f"| Owner | {md(case['owner']) or 'n/a'} |", f"| Stage | {md(case['lifecycle']) or 'n/a'} |",
         f"| Users | {md(case['users']) or 'n/a'} |", f"| Assessed | {date.today():%d %b %Y} |", ""]
    if case["description"]:
        L += [case["description"], ""]
    if not result.get("complete"):
        L.append("Assessment incomplete. Open items: " + ", ".join(result.get("missing", [])) + ".")
    elif not result["is_ai"]:
        L += ["## Result", "", f"Not AI. {case['rationale'].get('P1', 'Out of scope under MAS 1.3.')}"]
    else:
        d = decide(result, case["controls"], RULES)
        dm = result["dimensions"]
        L += ["## Result", "", "| Dimension | Rating | Score |", "|---|---|---:|"]
        L += [f"| {n} | {LEVEL_NAME[v['level']]} | {v['average']:.2f} |" for n, v in
              (("Impact", dm["impact"]), ("Complexity", dm["complexity"]), ("Reliance", dm["reliance"]),
               ("Likelihood", result["likelihood"]))]
        L += [f"| **Inherent risk tier** | **{result['tier']}** | |", "",
              f"- Launch readiness: **{d['label']}**. {d['residual']}",
              f"- Controls met: {d['in_place']} / {len(d['required'])}. Blocking gaps: {len(d['blocking_gaps'])}."]
        if result["flags"]:
            L.append("- Control triggers: " + ", ".join(RULES["flags"][f] for f in result["flags"]) + ".")
        if dm["impact"]["override"]:
            L.append("- Severity override applied (I1 and I4 both High).")
        L += ["", "## Risk scoring", "", "| Factor | Answer | Rating | Rationale |", "|---|---|---|---|"]
        for q in RULES["questions"]:
            if q.get("derived_from"):
                continue
            v = case["answers"].get(q["id"])
            label = next((o["label"] for o in q["options"] if o["value"] == v), "n/a")
            L.append(f"| {q['id']} {q['text']} | {label} | {LEVEL_NAME.get(v, 'n/a')} | {md(case['rationale'].get(q['id']))} |")
        L += ["", "## Open gaps", ""]
        if not d["gaps"]:
            L.append("None.")
        else:
            L += ["| Control | Status | Blocking | Note |", "|---|---|---|---|"]
            for g in d["gaps"]:
                x = case["controls"].get(g["id"], {})
                L.append(f"| {g['id']} {g['title']} | {STATUS_LABEL[x.get('status', 'missing')]} | "
                         f"{'Yes' if g['blocking'] else 'No'} | {md(x.get('note'))} |")
    L += ["", "---", "", f"{RULES['meta']['name']} v{RULES['meta']['version']}. Sources: "
          + "; ".join(s["title"] for s in RULES["meta"]["sources"]) + ".", "", RULES["meta"]["disclaimer"]]
    return "\n".join(L)


def show_report(case: dict, result: dict) -> None:
    text = report_markdown(case, result)
    st.subheader("4. Assessment summary")
    st.download_button("Download (Markdown)", text, file_name=f"{case['id']}_assessment.md", mime="text/markdown")
    with st.container(border=True):
        st.markdown(text)


# ---------------------------------------------------------------- methodology

def show_method() -> None:
    st.markdown("**Methodology**")
    st.write(RULES["method"]["summary"])
    for i, step in enumerate(RULES["method"]["steps"], 1):
        head, rest = step.split(":", 1)
        rest = rest.strip()
        st.markdown(f"{i}. **{head}.** {rest[0].upper() + rest[1:]}")
    st.markdown("**Control library**")
    st.dataframe(pd.DataFrame([{"ID": c["id"], "Control": c["title"], "Required from": c["min_tier"],
                                "Trigger": ", ".join(RULES["flags"][w] for w in c["when"]) or "All",
                                "Blocking from": c["blocking_from"] or "Never", "Source": c["refs"]}
                               for c in RULES["controls"]]), hide_index=True, width="stretch")


if choice == "PORTFOLIO":
    show_portfolio()
else:
    show_assess()
