# AI Use Case Risk Assessment

A rules-driven assessment tool that operationalises the **MAS Guidelines on Artificial Intelligence Risk Management** (October 2026). It classifies an AI use case, rates its inherent risk, maps the required controls to source paragraphs and returns a launch readiness decision.

[![tests](https://github.com/zoe-lan/ai-risk-assessment/actions/workflows/tests.yml/badge.svg)](https://github.com/zoe-lan/ai-risk-assessment/actions/workflows/tests.yml)

**[Live tool](https://zoe-lan.github.io/ai-risk-assessment/web/)** · **[Case study (PDF)](docs/case-study.pdf)** · **[Full assessment record](docs/RULES_REVIEW.md)** · [LinkedIn](https://www.linkedin.com/in/lanzoe/) · [GitHub](https://github.com/zoe-lan)

**1-minute demo** (silent, with captions):

<!-- Demo video: in the GitHub web editor, drag the MP4 file onto the blank line below this comment, then commit. -->


![At a glance: from the MAS requirement to a launch decision](docs/images/at-a-glance.png)

## Problem

MAS expects financial institutions to identify their AI, maintain an inventory and rate each use case's risk materiality on impact, complexity and reliance (Sections 3–4, from 7 October 2027), then apply life cycle controls in proportion to that rating (Section 5, by 7 October 2028). The Guidelines require a documented, consistently applied method but do not prescribe one. This project provides that method and the tooling to run it.

## The tool

Two builds share one rules engine: a static web app (HTML and JavaScript, hosted on GitHub Pages) and a Streamlit app (Python). The portfolio view aggregates all use cases into a risk heat map and an AI inventory.

![Portfolio view: headline finding, risk heat map and AI inventory](docs/images/portfolio.png)

The assessment view recalculates the risk tier and launch readiness as each factor is scored, and records a rationale for every rating.

![Assessment view: factor scoring beside the live result panel](docs/images/assessment.png)

## Method

Every step maps to a MAS or IMDA paragraph, so each output can be traced to its source.

![Five-step method: classify, score, tier, map controls, decide](docs/images/method.png)

Twelve factors are scored from 1 to 3. Impact is averaged, with an override when an error would be both severe and irreversible. Likelihood combines complexity and reliance. A 3 × 3 matrix sets the inherent risk tier, which drives control selection.

![Scoring model: three MAS dimensions combined into an inherent risk tier](docs/images/scoring-model.png)

<details>
<summary><b>Design decisions</b></summary>

| Decision | Choice | Rationale |
|---|---|---|
| Combining factors | Average within each dimension | A maximum would push almost every use case that touches personal data into High. |
| Severe, irreversible errors | Override sets impact to High | Averaging must not hide an error that is both severe and irreversible. |
| Likelihood | Complexity and reliance combined | Mirrors the IMDA agentic framework while keeping the three MAS dimensions intact. |
| Blocking controls | 17 controls block launch at their tier | Separates "fix before launch" from "fix under agreed conditions". |
| Kill switch | Blocking at High | Stricter than MAS, which asks firms to consider one for high-risk AI (5.23(b)). A deliberate policy choice. |
| Single rules file | Both builds read `rules/rules.json` | One change updates both; an automated test proves they agree. |

</details>

## Control library

31 controls across 14 areas, from governance and data to testing, monitoring, change management and agent limits. Controls are cumulative by tier and activated by five triggers: generative AI, AI agent, vendor model, customer impact and decisions about individuals. Seventeen are blocking; the rest can be closed under agreed conditions.

![Control assessment: required controls with blocking items flagged](docs/images/controls.png)

## Results: FundCo case study

FundCo is a fictional Singapore transfer agent and fund administrator. Eight use cases were assessed: four common to most organisations, three specific to fund administration and one rules-based tool classified as not AI.

![Results: 4 of 7 AI use cases not ready; blocking gaps by control area](docs/images/results.png)

- **Assurance is the bottleneck.** Testing and independent review account for 8 of the 16 blocking gaps.
- **Low risk still needs baseline controls.** A Low-tier coding assistant is blocked by vendor terms that permit use of the firm's code.
- **Vendor claims are not evidence.** Document extraction relies on vendor-reported accuracy; MAS 5.10 expects testing in the firm's own context.

The deep dive shows how redesign and controls move a high-risk AI agent from Not ready to Conditional without changing its inherent tier.

![Deep dive: redesigning the dealing exception agent](docs/images/redesign.png)

Every rating, rationale and control gap is in the [full assessment record](docs/RULES_REVIEW.md).

## Architecture

```mermaid
flowchart LR
    R["rules/rules.json<br/>questions, scoring, controls"] --> P["app/engine.py"]
    R --> J["web/engine.js"]
    P --> S["Streamlit app"]
    J --> W["Static web app<br/>GitHub Pages"]
    P --> T["Parity test, 508 cases<br/>GitHub Actions"]
    J --> T
```

## Skills demonstrated

| Area | Skills |
|---|---|
| AI governance and risk | AI risk tiering · control design · regulatory mapping (MAS, IMDA) · third-party AI risk · agentic AI guardrails · AI inventory |
| Consulting and analysis | Requirements analysis · methodology design · gap analysis · executive reporting · data visualisation |
| Product delivery | Problem framing · MVP scoping · design for non-technical users · iterative redesign · demo and documentation |
| Engineering | Python · JavaScript · Streamlit · Plotly · rules engine design · automated testing · CI with GitHub Actions · GitHub Pages |

<details>
<summary><b>Run it locally</b></summary>

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

The web version needs nothing: open `web/index.html` in a browser.

</details>

<details>
<summary><b>Change the rules</b></summary>

Edit `rules/rules.json`, then:

```bash
python scripts/build_web.py      # rebuild the web page
python scripts/export_review.py  # refresh the assessment record
python tests/test_parity.py      # confirm both engines agree (needs Node.js)
```

GitHub Actions runs the parity test and checks that `web/index.html` is up to date on every push.

</details>

<details>
<summary><b>Repository structure</b></summary>

```
rules/rules.json         single source of truth: questions, scoring, controls, examples
app/engine.py            scoring engine (Python)
app/streamlit_app.py     Streamlit app
web/engine.js            scoring engine (JavaScript twin of engine.py)
web/template.html        web page template
web/index.html           built web page (generated; do not edit by hand)
scripts/build_web.py     builds web/index.html from template, engine and rules
scripts/export_review.py writes docs/RULES_REVIEW.md
tests/test_parity.py     checks the Python and JavaScript engines agree (508 cases)
docs/                    assessment record, case study and images
```

</details>

## Limitations

- The method is an interpretation of MAS and IMDA guidance, not a regulator-endorsed model.
- Factor weights are equal and uncalibrated; controls are scored on presence, not effectiveness.
- FundCo and all assessments are fictional.

## Sources

- MAS, *Guidelines on Artificial Intelligence Risk Management* (7 October 2026): [media release](https://www.mas.gov.sg/news/media-releases/2026/mas-sets-out-supervisory-expectations-on-responsible-ai-adoption-by-financial-institutions)
- IMDA, *Model AI Governance Framework for Agentic AI*, v1.5 (20 May 2026): [factsheet](https://www.imda.gov.sg/resources/press-releases-factsheets-and-speeches/factsheets/2026/updated-model-ai-governance-framework-for-agentic-ai)

## License

Code: MIT, see [LICENSE](LICENSE). The MAS and IMDA documents are not included; follow the links above. Independent case study; not legal or regulatory advice.

---

**Zoe (Xiaojin) Lan** · [LinkedIn](https://www.linkedin.com/in/lanzoe/) · [GitHub](https://github.com/zoe-lan)
