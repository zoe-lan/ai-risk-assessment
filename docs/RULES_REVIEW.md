# Rules review: AI Use Case Risk Assessment v0.3

Independent case study. Company, use cases and assessments are fictional. The method is the author's interpretation of the sources and is not legal or regulatory advice.

Every rating, rationale, control gap and readiness decision in the worked example, generated from
rules/rules.json. To change a judgment, edit that file, then run scripts/build_web.py and this script.

## Summary of use cases

| ID | Use case | Impact | Complexity | Reliance | Likelihood | Tier | Controls met | Readiness |
|---|---|---|---|---|---|---|---|---|
| UC0 | Cash reconciliation matching (rules-based) | n/a | n/a | n/a | n/a | Not AI | n/a | Out of scope |
| UC1 | Operations procedures assistant | Low (1.40) | Medium (2.00) | Low (1.00) | Medium | **Low** | 7 / 7 | Ready |
| UC2 | Developer coding assistant | Low (1.40) | Medium (2.00) | Medium (1.67) | Medium | **Low** | 4 / 7 | Not ready |
| UC3 | Investor enquiry copilot | Medium (2.20) | Medium (2.25) | Medium (2.00) | Medium | **Medium** | 15 / 18 | Conditional |
| UC4 | KYC document extraction | Medium (2.40) | Medium (2.00) | Medium (2.33) | Medium | **Medium** | 8 / 17 | Not ready |
| UC5 | Dealing instruction extraction | High (2.60) | Medium (2.25) | Medium (2.33) | Medium | **High** | 20 / 25 | Not ready |
| UC6A | Dealing exception agent (as proposed) | High (2.60) | High (2.75) | High (2.67) | High | **High** | 8 / 29 | Not ready |
| UC6B | Dealing exception agent (redesigned) | High (2.60) | High (2.75) | Medium (2.00) | High | **High** | 26 / 29 | Conditional |

## Method

MAS requires a documented, consistently applied method for rating impact, complexity and reliance (4.10–4.12) but does not prescribe one. This tool scores each factor from 1 to 3 and combines the results in an impact × likelihood matrix, treating complexity and reliance as likelihood drivers, as IMDA does for agents (2.1.1).

- Classify: confirm the system meets the MAS definition of AI (1.3). Rules-based tools and RPA are out of scope.
- Score: rate each factor Low (1), Medium (2) or High (3). Each dimension takes the average of its factors, rounded half up.
- Override: if worst-case consequence (I1) and irreversibility (I4) are both High, impact is High.
- Likelihood: average of complexity and reliance, rounded half up.
- Tier: read from the impact × likelihood matrix.
- Controls: the tier and control triggers (generative AI, agent, vendor model, customer impact, individual decisions) set the required controls.
- Readiness: all controls met is Ready; non-blocking gaps only is Conditional; any blocking gap is Not ready (MAS 4.11).

---

## UC0: Cash reconciliation matching (rules-based)

Python scripts match bank cash to expected subscription and redemption flows using fixed rules. Breaks go to an exception queue.

*Owner:* Head of Fund Accounting · *Stage:* Live · *Users:* Reconciliation team · *Category:* TA-specific

**Not AI.** Fixed matching rules and tolerances; no learning from data. Out of scope under MAS 1.3 and footnote 6.

---

## UC1: Operations procedures assistant

LLM assistant that answers staff questions from internal procedure manuals, with source citations.

*Owner:* Head of Operations Excellence · *Stage:* Pilot (live) · *Users:* 120 operations staff · *Category:* Universal

**Profile:** P1: Generative AI / LLM · P2: No · P3: Third-party API

| Factor | Question | Answer | Rating | Rationale |
|---|---|---|---|---|
| I1 | Worst realistic consequence of an error | Rework, delay or internal cost | Medium | A wrong step causes rework; maker-checker limits loss. |
| I2 | Who is affected | Internal staff only | Low | Internal users only. |
| I3 | Data sensitivity | Confidential business data | Medium | Confidential procedures; no investor data ingested. |
| I4 | Reversibility and scale | Caught before effect, or single case | Low | Single case; source can be checked before acting. |
| I5 | Influence on decisions about individuals | None | Low | Not used for investor decisions. |
| C2 | Maturity of the application | Established in the industry | Low | Common across the industry. |
| C3 | Explainability and visibility | Partly explainable (sources, confidence scores) | Medium | Cites sources; wording is generated. |
| C4 | Dependencies | One or two systems | Medium | Procedure library and LLM API. |
| R1 | Reliance on the AI output | One input to a human decision | Low | The procedure remains the authority. |
| R2 | Autonomy of action | Informs a human only | Low | Text output only. |
| R3 | Error detectability | Easy to verify | Low | Source link allows a quick check. |

**Result:** Impact Low, complexity Medium, reliance Low. Likelihood Medium. Tier **Low**. Controls met 7 / 7. Readiness **Ready**.


**Conclusion:** Low tier. All baseline controls in place.

---

## UC2: Developer coding assistant

Vendor AI code completion in developers' IDE for platform integration work.

*Owner:* Head of Technology · *Stage:* Proposed · *Users:* 25 developers · *Category:* Universal

**Profile:** P1: Generative AI / LLM · P2: No · P3: Embedded in vendor software

| Factor | Question | Answer | Rating | Rationale |
|---|---|---|---|---|
| I1 | Worst realistic consequence of an error | Rework, delay or internal cost | Medium | Defects caught in review and testing; outcome is rework. |
| I2 | Who is affected | Internal staff only | Low | Developers only; release controls apply. |
| I3 | Data sensitivity | Confidential business data | Medium | Source code is shared with the vendor. |
| I4 | Reversibility and scale | Caught before effect, or single case | Low | Code is reviewed and tested before release. |
| I5 | Influence on decisions about individuals | None | Low | Not applicable. |
| C2 | Maturity of the application | Established in the industry | Low | Widely adopted. |
| C3 | Explainability and visibility | Opaque, or limited vendor visibility | High | Vendor model with limited visibility. |
| C4 | Dependencies | Standalone | Low | Standalone plug-in. |
| R1 | Reliance on the AI output | One input to a human decision | Low | Developer decides on each suggestion. |
| R2 | Autonomy of action | Drafts actions for approval | Medium | Suggestions require acceptance. |
| R3 | Error detectability | Requires effort at volume | Medium | Plausible-looking defects need careful review. |

**Result:** Impact Low, complexity Medium, reliance Medium. Likelihood Medium. Tier **Low**. Controls met 4 / 7. Readiness **Not ready**.

| Gap | Status | Blocking | Note |
|---|---|---|---|
| GOV-3 Permitted use and review cycle | Partial | No | Not yet on approved list. |
| GOV-4 User training and output labelling | Missing | No | No guidance on reviewing AI-suggested code. |
| TPR-1 Vendor contract terms | Missing | Yes | Standard terms allow vendor use of code for service improvement. |

**Conclusion:** Low tier, but blocked by vendor data terms.

---

## UC3: Investor enquiry copilot

Drafts replies to investor and distributor emails using CRM, read-only holdings and procedures. Officers review and send every reply.

*Owner:* Head of Investor Services · *Stage:* Pilot · *Users:* 30 officers; 1,500 enquiries a month · *Category:* Universal

**Profile:** P1: Generative AI / LLM · P2: No · P3: Third-party API

| Factor | Question | Answer | Rating | Rationale |
|---|---|---|---|---|
| I1 | Worst realistic consequence of an error | Financial loss, customer harm or regulatory breach | High | A wrong cut-off time or dealing status could cause a missed dealing day. |
| I2 | Who is affected | Customers, indirectly | Medium | Replies are sent by staff, not the AI. |
| I3 | Data sensitivity | Personal or transaction data | High | Investor identity and holdings in prompts. |
| I4 | Reversibility and scale | Reversible with effort, limited cases | Medium | Correctable, but the investor may act first. |
| I5 | Influence on decisions about individuals | None | Low | No eligibility decisions. |
| C2 | Maturity of the application | New to the firm | Medium | Common in customer service; new to FundCo. |
| C3 | Explainability and visibility | Partly explainable (sources, confidence scores) | Medium | Sources shown; wording is generated. |
| C4 | Dependencies | One or two systems | Medium | CRM and holdings lookup. |
| R1 | Reliance on the AI output | Human reviews, usually accepts | Medium | Drafts are usually sent with light edits. |
| R2 | Autonomy of action | Drafts actions for approval | Medium | Draft only; officer sends. |
| R3 | Error detectability | Requires effort at volume | Medium | Review thins during month-end peaks. |

**Result:** Impact Medium, complexity Medium, reliance Medium. Likelihood Medium. Tier **Medium**. Controls met 15 / 18. Readiness **Conditional**.

| Gap | Status | Blocking | Note |
|---|---|---|---|
| TRN-1 Customer disclosure and redress | Partial | No | Complaints channel exists; AI drafting not disclosed. |
| MON-1 Performance monitoring | Partial | No | Manual weekly sampling only. |
| CHG-1 Change management | Partial | No | Prompt changes not version-controlled. |

**Conclusion:** Medium tier. Conditional on disclosure, monitoring and change management.

---

## UC4: KYC document extraction

Vendor document AI extracts onboarding data from identity and address documents. Low-confidence fields go to a checker.

*Owner:* Head of Investor Onboarding · *Stage:* Proposed · *Users:* Onboarding team; 2,000 accounts a year · *Category:* Universal

**Profile:** P1: Advanced ML (e.g. deep learning, document AI) · P2: No · P3: Embedded in vendor software

| Factor | Question | Answer | Rating | Rationale |
|---|---|---|---|---|
| I1 | Worst realistic consequence of an error | Financial loss, customer harm or regulatory breach | High | Incorrect KYC data creates AML/CFT exposure. |
| I2 | Who is affected | Customers, indirectly | Medium | Staff make the onboarding decision. |
| I3 | Data sensitivity | Personal or transaction data | High | Identity documents. |
| I4 | Reversibility and scale | Reversible with effort, limited cases | Medium | Errors persist until periodic review. |
| I5 | Influence on decisions about individuals | Indirect input | Medium | Feeds onboarding and screening decisions. |
| C2 | Maturity of the application | Established in the industry | Low | Mature technology. |
| C3 | Explainability and visibility | Opaque, or limited vendor visibility | High | Vendor model; confidence scores only. |
| C4 | Dependencies | One or two systems | Medium | Document store and onboarding system. |
| R1 | Reliance on the AI output | Human reviews, usually accepts | Medium | High-confidence fields are not reviewed. |
| R2 | Autonomy of action | Drafts actions for approval | Medium | Populates records; checker approves the account. |
| R3 | Error detectability | Hard to detect, or sampled only | High | High-confidence errors are not surfaced. |

**Result:** Impact Medium, complexity Medium, reliance Medium. Likelihood Medium. Tier **Medium**. Controls met 8 / 17. Readiness **Not ready**.

| Gap | Status | Blocking | Note |
|---|---|---|---|
| GOV-4 User training and output labelling | Partial | No | Checker training not yet delivered. |
| DAT-2 Data quality and lineage | Partial | No | Document mix not profiled. |
| TPR-2 Vendor AI testing in own context | Missing | No | Vendor-reported accuracy only. |
| DOC-1 Design and model selection record | Partial | No | Configuration not documented. |
| FAI-1 Fairness risk review | Missing | No | Accuracy not tested across document types and scripts. |
| TST-1 Pre-deployment testing | Partial | Yes | No testing on FundCo documents. |
| REV-1 Independent pre-launch review | Missing | Yes | No independent review scheduled. |
| MON-1 Performance monitoring | Missing | No | No post-launch accuracy monitoring. |
| CHG-1 Change management | Partial | No | Vendor updates applied automatically. |

**Conclusion:** Medium tier. Blocked pending own-context testing and independent review.

---

## UC5: Dealing instruction extraction

LLM extracts subscription, redemption and switch instructions from emails and forms into draft orders for checker release.

*Owner:* Head of Dealing · *Stage:* Pilot · *Users:* Dealing team; 6,000 instructions a month · *Category:* TA-specific

**Profile:** P1: Generative AI / LLM · P2: No · P3: Third-party API

| Factor | Question | Answer | Rating | Rationale |
|---|---|---|---|---|
| I1 | Worst realistic consequence of an error | Financial loss, customer harm or regulatory breach | High | A wrong amount or fund results in a mispriced deal. |
| I2 | Who is affected | Customers, directly (money, holdings or data) | High | Directly affects investor holdings. |
| I3 | Data sensitivity | Personal or transaction data | High | Identity and transaction data. |
| I4 | Reversibility and scale | Irreversible, or affects many cases | High | Post-NAV corrections require compensation; errors can repeat. |
| I5 | Influence on decisions about individuals | None | Low | Not applicable. |
| C2 | Maturity of the application | New to the firm | Medium | Used by peers; new to FundCo. |
| C3 | Explainability and visibility | Partly explainable (sources, confidence scores) | Medium | Fields shown beside source; extraction is generated. |
| C4 | Dependencies | One or two systems | Medium | Inbox, scanning and order system. |
| R1 | Reliance on the AI output | Human reviews, usually accepts | Medium | Complete-looking orders tend to be released. |
| R2 | Autonomy of action | Drafts actions for approval | Medium | Draft orders need checker release. |
| R3 | Error detectability | Hard to detect, or sampled only | High | Volume peaks before cut-off. |

**Result:** Impact High, complexity Medium, reliance Medium. Likelihood Medium. Tier **High**. Controls met 20 / 25. Readiness **Not ready**.

| Gap | Status | Blocking | Note |
|---|---|---|---|
| HUM-2 Oversight effectiveness monitoring | Partial | No | Override data captured, not reviewed. |
| SEC-2 Security testing | Missing | No | Red teaming not scheduled. |
| REV-2 Independent validation | Missing | Yes | Validation not started. |
| MON-3 Kill switch | Partial | Yes | No named owner or runbook. |
| MON-4 Periodic revalidation | Missing | No | No revalidation schedule. |

**Conclusion:** High tier. Blocked pending independent validation and kill switch.

---

## UC6A: Dealing exception agent (as proposed)

Agent resolves dealing exceptions across order, cash and investor systems. It auto-matches payments within tolerance and emails distributors without approval.

*Owner:* Head of Dealing · *Stage:* Proposed · *Users:* Exceptions team; 900 exceptions a month · *Category:* TA-specific

**Profile:** P1: Generative AI / LLM · P2: Yes · P3: Third-party API

| Factor | Question | Answer | Rating | Rationale |
|---|---|---|---|---|
| I1 | Worst realistic consequence of an error | Financial loss, customer harm or regulatory breach | High | Misallocated cash; data sent to the wrong distributor. |
| I2 | Who is affected | Customers, directly (money, holdings or data) | High | Directly affects investor orders. |
| I3 | Data sensitivity | Personal or transaction data | High | Investor, bank and transaction data. |
| I4 | Reversibility and scale | Irreversible, or affects many cases | High | Emails are irreversible; errors can repeat at scale. |
| I5 | Influence on decisions about individuals | None | Low | Not applicable. |
| C2 | Maturity of the application | Novel, few precedents | High | Few industry precedents. |
| C3 | Explainability and visibility | Partly explainable (sources, confidence scores) | Medium | Steps logged; reasoning is generated. |
| C4 | Dependencies | Multiple systems or chained models | High | Four systems plus LLM API. |
| R1 | Reliance on the AI output | AI output is the decision | High | Agent action is final within scope. |
| R2 | Autonomy of action | Executes actions directly | High | Executes matches and sends emails. |
| R3 | Error detectability | Requires effort at volume | Medium | Post-hoc sampling only. |

**Result:** Impact High, complexity High, reliance High. Likelihood High. Tier **High**. Controls met 8 / 29. Readiness **Not ready**.

| Gap | Status | Blocking | Note |
|---|---|---|---|
| GOV-1 AI inventory registration | Partial | Yes | Agent tools and access not recorded. |
| GOV-4 User training and output labelling | Missing | No | No supervision training. |
| TPR-2 Vendor AI testing in own context | Partial | No | No regression tests for model updates. |
| DOC-1 Design and model selection record | Partial | No | Prompt and tool versions not tracked. |
| TRN-1 Customer disclosure and redress | Missing | No | AI-generated emails not disclosed. |
| TRN-2 Output explainability | Partial | No | No reviewer-facing explanation. |
| HUM-1 Human review and override | Partial | Yes | Post-hoc sampling only. |
| HUM-2 Oversight effectiveness monitoring | Missing | No | No oversight metrics. |
| HUM-3 Approval checkpoints for agent actions | Missing | Yes | No approval before actions. |
| AGT-1 Least privilege and hard limits | Missing | Yes | Write access to entire order system; prompt-only limits. |
| AGT-2 Agent identity and action logging | Partial | Yes | Shared service account. |
| TST-1 Pre-deployment testing | Partial | Yes | No pass thresholds agreed. |
| TST-2 Generative AI risk testing | Partial | Yes | No prompt-injection tests. |
| TST-3 End-to-end agent testing | Missing | Yes | No end-to-end testing. |
| SEC-2 Security testing | Missing | No | No security testing. |
| REV-1 Independent pre-launch review | Missing | Yes | No independent review. |
| REV-2 Independent validation | Missing | Yes | No independent validation. |
| MON-1 Performance monitoring | Missing | No | No metrics defined. |
| MON-3 Kill switch | Missing | Yes | Suspension requires an IT change. |
| MON-4 Periodic revalidation | Missing | No | No revalidation schedule. |
| CHG-1 Change management | Missing | No | Model version not pinned. |

**Conclusion:** High tier. Not ready: the agent acts without approval and is over-privileged.

---

## UC6B: Dealing exception agent (redesigned)

Same agent with read-only access, human approval for every action and hard limits (SGD 50,000 cap, distributor allow-list). Piloted with one client.

*Owner:* Head of Dealing · *Stage:* Proposed (pilot) · *Users:* Exceptions team; one-client pilot · *Category:* TA-specific

**Profile:** P1: Generative AI / LLM · P2: Yes · P3: Third-party API

| Factor | Question | Answer | Rating | Rationale |
|---|---|---|---|---|
| I1 | Worst realistic consequence of an error | Financial loss, customer harm or regulatory breach | High | Consequence unchanged by the redesign. |
| I2 | Who is affected | Customers, directly (money, holdings or data) | High | Directly affects investor orders. |
| I3 | Data sensitivity | Personal or transaction data | High | Investor, bank and transaction data. |
| I4 | Reversibility and scale | Irreversible, or affects many cases | High | Approved emails remain irreversible. |
| I5 | Influence on decisions about individuals | None | Low | Not applicable. |
| C2 | Maturity of the application | Novel, few precedents | High | Few industry precedents. |
| C3 | Explainability and visibility | Partly explainable (sources, confidence scores) | Medium | Evidence shown for each proposal. |
| C4 | Dependencies | Multiple systems or chained models | High | Same systems, read-only. |
| R1 | Reliance on the AI output | Human reviews, usually accepts | Medium | A human approves each action. |
| R2 | Autonomy of action | Drafts actions for approval | Medium | No action without approval. |
| R3 | Error detectability | Requires effort at volume | Medium | Rubber-stamping risk, monitored under HUM-2. |

**Result:** Impact High, complexity High, reliance Medium. Likelihood High. Tier **High**. Controls met 26 / 29. Readiness **Conditional**.

| Gap | Status | Blocking | Note |
|---|---|---|---|
| HUM-2 Oversight effectiveness monitoring | Partial | No | Dashboard in build; weekly manual review. |
| SEC-2 Security testing | Partial | No | Red team booked before scale-up. |
| MON-4 Periodic revalidation | Partial | No | Schedule pending approval. |

**Conclusion:** High tier. Conditional: controls bring residual risk within appetite.

---

## Control library

| ID | Control | Required from | Only if | Blocking from | Source |
|---|---|---|---|---|---|
| GOV-1 | AI inventory registration | Low | Always | Low | MAS 4.5–4.9, fn 25 |
| GOV-2 | Materiality assessment approval | Low | Always | Low | MAS 4.10–4.13 |
| GOV-3 | Permitted use and review cycle | Low | Always | Never | MAS 2.5 |
| GOV-4 | User training and output labelling | Low | Always | Never | MAS 2.5, 5.5, 5.9; IMDA 2.4 |
| DAT-1 | Data classification and PDPA review | Low | Always | Low | MAS 5.4 |
| DAT-2 | Data quality and lineage | Medium | Always | Never | MAS 5.4 |
| TPR-1 | Vendor contract terms | Low | Vendor model | Low | MAS 5.10, 5.11(f); IMDA 2.2.1 |
| TPR-2 | Vendor AI testing in own context | Medium | Vendor model | Never | MAS 5.10 |
| DOC-1 | Design and model selection record | Medium | Always | Never | MAS 5.12–5.13, 5.17 |
| TRN-1 | Customer disclosure and redress | Medium | Customer impact | Never | MAS 5.5–5.6 |
| TRN-2 | Output explainability | High | Always | Never | MAS 5.6 |
| FAI-1 | Fairness risk review | Medium | Individual decisions | Never | MAS 5.7 |
| FAI-2 | Formal fairness assessment | High | Individual decisions | High | MAS 5.8 |
| HUM-1 | Human review and override | Medium | Always | Medium | MAS 5.9 |
| HUM-2 | Oversight effectiveness monitoring | High | Always | Never | MAS 5.9; IMDA 2.2.2 |
| HUM-3 | Approval checkpoints for agent actions | Medium | AI agent | Medium | IMDA 2.2.2 |
| AGT-1 | Least privilege and hard limits | Low | AI agent | Low | IMDA 2.1.2, 2.3.1; MAS 1.11, 5.22(a) |
| AGT-2 | Agent identity and action logging | Low | AI agent | Low | IMDA 2.1.2, 2.3.3; MAS fn 25 |
| TST-1 | Pre-deployment testing | Medium | Always | Medium | MAS 5.14 |
| TST-2 | Generative AI risk testing | Medium | Generative AI | Medium | MAS 5.15, 1.10 |
| TST-3 | End-to-end agent testing | Medium | AI agent | Medium | MAS 5.15; IMDA 2.3.2 |
| SEC-1 | Access and environment security | Low | Always | Low | MAS 5.16 |
| SEC-2 | Security testing | High | Always | Never | MAS 5.22(b) |
| REV-1 | Independent pre-launch review | Medium | Always | Medium | MAS 5.18, 5.20 |
| REV-2 | Independent validation | High | Always | High | MAS 5.19 |
| MON-1 | Performance monitoring | Medium | Always | Never | MAS 5.23 |
| MON-2 | Prompt and output logging | Medium | Generative AI | Never | MAS 5.23(d) |
| MON-3 | Kill switch | High | Always | High | MAS 5.3, 5.23(b) |
| MON-4 | Periodic revalidation | High | Always | Never | MAS 5.24 |
| CHG-1 | Change management | Medium | Always | Never | MAS 5.25 |
| CON-1 | Tested fallback | High | Always | High | MAS 5.3, 5.11(e) |
