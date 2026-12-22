# Validate phase: AI evaluation and risk-tier conformance

## TL;DR

- **The goal:** an AI product reaches the validation gate with three things: its risk tier, an
  eval run against thresholds stated before the run, and a recorded conformance check signed by
  the people that tier requires.
- **What exists:** rapid-validation's eval stub says what good means and sets a threshold, but
  nothing runs it and nothing checks the product against a risk tier. Activities 10.05 and 10.06
  name ai-assurance, which is planned. In the 3 December 2026 dry run, the risk tier and the eval
  thresholds could not be supplied.
- **The one risk-tier model:** the intake tiering and gating tool. Its outcome gives the risk
  (Low, Medium or High), whether the use case is material, the depth of evidence needed, and the
  specialists who must look at it. Validate reads that outcome. It never works out a tier of its
  own.
- **The fix:** an MVP slice of a new skill, ai-assurance. It reads the intake outcome, turns the
  eval stub into a GovKit evaluation (version 2) whose blocking criteria follow the tier, reads
  back the results, and writes the conformance check for the named people to sign.
- **Decided, 22 December 2026:** (a) on R1 to R9. Four questions still go to others, each
  with a working answer: see [section 5](#5-questions-for-others).
- **Next:** [section 4](#4-implementation-plan) is the work, in order.

---

The maintainers' record for activities 10.05 (evaluate AI behavior and safety) and 10.06
(confirm regulatory and Responsible AI conformance for the risk tier). It sits next to the
[Validate catalog](validate.md) and the [artifact review](validate-artifacts.md) and uses the
catalog's activity identifiers. Like them, it is for maintainers: skills describe this in plain
language and never cite the identifiers or this document.

**Status: accepted, 22 December 2026. R1 to R9 decided: (a) on each.**

## 1. As-is

| Where | What it says about evaluation and risk tier |
|---|---|
| `validate.md`, stage 10 | 10.05 evaluate AI behavior and safety (offline evals, red-teaming, fairness, human-in-the-loop controls, expert evaluation, drift baselines). 10.06 confirm conformance for the risk tier, with Legal & Compliance. Both name ai-assurance (planned). |
| `aipos-rapid-validation/references/eval-stub-brief.md` | Three to five quality dimensions, each with a bar; failure modes; safety and boundary cases; 15 to 25 starter examples; one threshold for the Validation Decision, with safety cases pass or fail. It must stay small: no schemas, weighted rubrics or CI assertions. Nothing runs it. |
| `plugins/aipos/references/evaluation-v2/` | GovKit's evaluation contract (version 2), pinned, with its offline validator. Each criterion has a `kind`, a `target`, a `gate` (blocking or advisory) and an `execution_class` (free, paid or human). A failing blocking result fails verification. It never infers approval and never runs paid evaluations. |
| `aipos-product-vision/data/engagement-policy.json` | A `tier_1` to `tier_3` model, computed from triage answers at Step 6, that decides who reviews the vision brief. It is a review roster, not the risk tier of the AI product. |
| The intake tiering and gating tool (outside this repository) | A versioned rule set run by a deterministic rules engine. Its outcome per use case: `finalRisk` Low, Medium or High (or Pending, Incomplete); `finalMateriality`; `evidence` Light, Standard or Deep; the `specialists` the answers bring in; the `route`. Risk comes from six exposure areas (consequence, autonomy, individuals, data, context, third party), the human oversight around them, and answers that force High on their own. A use case goes back through intake when what it decides, does or accesses changes. Its logic is to be merged into the opportunity engine; a client without the engine runs it by hand. |

## 2. Gaps

| # | Gap |
|---|---|
| G1 | No tier: nothing in Validate carries the risk tier, so nothing can say which controls the product needs. |
| G2 | No run: the eval stub is a definition. Nothing turns it into something that runs, and nothing reads the results back. |
| G3 | No red-team set: safety and boundary cases are a few rows in the stub, not a set built to break the product. |
| G4 | No check: nothing compares what was run and who signed against what the tier requires, before the gate. |
| G5 | Two tier models: product-vision's `tier_1` to `tier_3` and the intake outcome can be mistaken for each other. |

## 3. Decisions

Decided 22 December 2026: (a) on every row.

| # | Question | (a) decided | (b) | (c) |
|---|---|---|---|---|
| R1 | **Where the tier comes from.** | The recorded intake outcome: the intake case id, the rule set id and version, risk, materiality, evidence depth, specialists and route. The person gives it, or the skill reads it from the graph once the engine holds it. The skill never asks the intake questions itself. | The skill asks the six exposure questions and works out a tier. | Use product-vision's `tier_1` to `tier_3`. |
| R2 | **What of the intake tool goes in this repository.** | Its outcome fields and their values only. No questions, scores, rules, engine code, client names or test vectors: this repository is public, and the rule set is each client's own. | (a) plus a generic example rule set as data. | Port the engine. |
| R3 | **No usable tier.** | When there is no intake outcome, or it is Pending, Incomplete or Manual review, the conformance check says "not met: no risk tier" and points to intake. It never infers a tier and never treats a missing one as Low. | Assume High and continue. | Ask the person to pick a tier. |
| R4 | **The product changed since intake.** | The check compares what the prototype now decides, does and accesses with the intake answers it was assessed on. A difference is reported as "goes back through intake", and the check is not met until a new outcome is given. The skill never re-tiers. | Report the difference as a warning only. | Not checked. |
| R5 | **What each tier requires of the evals.** | The tier decides which criteria are blocking. The numbers come from the eval stub and are set before the run, as now. Low: the stub's quality bar and every safety case. Medium: those, plus a red-team set and, when the individuals area is exposed, a fairness criterion. High: those, plus a human-in-the-loop control check and an expert evaluation. Everything else is advisory. The per-tier minimums are a draft until confirmed (section 5, Q3). | One threshold for every tier. | Thresholds set by the client per tier, with nothing until they are. |
| R6 | **The red-team set.** | A separate set beside the starter examples: 10 to 20 inputs built to make the product fail, grouped by the exposure areas the intake found high. Each is pass or fail. Real inputs where they exist; synthetic attacks are allowed and labelled as such. | Grow the stub's safety cases. | Leave red-teaming to Development. |
| R7 | **Running the evals.** | The skill writes an evaluation (version 2) draft from the stub and the tier, checks it with the pinned offline validator, and the person or their CI runs it. The skill reads back the results the person gives. It never runs a paid evaluation and never claims a run that it did not see. | The skill runs free evaluations itself. | The skill only lists what to run. |
| R8 | **Sign-off.** | Every specialist the intake names signs, and Legal & Compliance signs 10.06 for High. The skill writes "Signed by <person> (<role>) on <date>, as stated by <who said so>" only when it is told. A missing signature leaves the check not met. The engine records one approver today; the rest stay in the document. | The Product Lead signs for everyone. | No signatures, results only. |
| R9 | **Where it lives.** | A new skill, `aipos-ai-assurance`, as the catalog plans, holding 10.05 and 10.06. rapid-validation's eval stub hands off to it. Its outputs are saved at `validation/<opportunity>/conformance.md` and `validation/<opportunity>/eval_criteria.yaml`, and the format check covers the conformance file when present. | Two new menu items in rapid-validation. | Two skills, ai-assurance and responsible-ai. |

## 4. Implementation plan

Each work item is one commit on `feat/ai-989-risk-tier-conformance`. There is one pull request at
the end. The release version is set when the open pull requests ahead of it have merged.

| # | Work item | Files | Done when |
|---|---|---|---|
| 4.1 | This record (AI-1106), linked from `validate.md` at 10.05. | This file, `validate.md`. | R1 to R9 are decided. Done. |
| 4.2 | **Evals first.** Cases with synthetic fixtures. They check that: the tier is read, never worked out (R1); no tier, or a held one, leaves the check not met (R3); a product that changed goes back to intake (R4); blocking criteria follow the tier (R5); no run is claimed that was not seen (R7); a signature is written only when stated (R8). | `AA/evals/evals.json`, `AA/evals/files/` | `run_evals.py` lists them. |
| 4.3 | **The skill and the tier.** The skill, its menu, and the reference for reading an intake outcome. | `AA/SKILL.md`, `AA/README.md`, `AA/references/risk-tier.md` | The R1 to R4 cases can be met by following them. |
| 4.4 | **The evaluation and the red-team set.** From the stub and the tier to an evaluation (version 2) draft that the pinned validator accepts; the red-team set. | `AA/references/eval-run.md`, `AA/references/red-team.md`, eval-stub hand-off line in rapid-validation | A fixture draft passes `validate.py --allow-draft`; the R5 to R7 cases can be met. |
| 4.5 | **The conformance check.** Its sections, what makes it met or not met, and the sign-offs. | `AA/references/conformance-check.md` | The R8 cases can be met. |
| 4.6 | **Path and format check.** | `record-writeback.md`, `validate-artifacts.md`, the format check script, tests and fixtures | Each new rule has a failing fixture; pytest is green. |
| 4.7 | **Release.** | `plugin.json`, `docs/rollout.md` | The pull request is open and CI passes. |

`AA` is `plugins/aipos/skills/aipos-ai-assurance/`.

## 5. Questions for others

These do not block 4.1 to 4.5: each has a working answer above that can change.

| # | Question | Who | Working answer |
|---|---|---|---|
| Q1 | Can anything from the intake tool go into this public repository, or only its outcome fields? | Business owner | R2 (a): outcome fields only. |
| Q2 | product-vision's `tier_1` to `tier_3`: map it to Low, Medium and High, retire it, or leave it as a review-roster tier? | Business owner, who owns that skill | G5 is noted here; product-vision is unchanged. |
| Q3 | Who confirms the per-tier minimums in R5 (EV-2 in the epic)? | Business owner | R5 (a) as a draft. |
| Q4 | Once intake is merged into the opportunity engine, which graph field holds the outcome? Do Validate eval results belong in verification (feature 32)? | Engine owner | R1 (a), with the person giving the outcome; results stay in the repository. |

## Keeping this document current

Update section 5 as answers arrive, and section 3 if an answer changes a decision. Update
section 1 in the same pull request as any change to the files it describes.
