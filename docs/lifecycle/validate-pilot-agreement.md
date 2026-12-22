# Validate phase: agreeing the pilot

## TL;DR

- **The goal:** when an opportunity needs a pilot, the person leaves 11.01 with a written
  agreement to take to the design partners. Every success criterion in it says which assumption
  it settles, the threshold, and what happens either way.
- **What exists:** rapid-validation names the pilot stage and lists pilots in its scope. A
  Solution Framing canvas can recommend running one. Nothing writes the agreement: in the
  3 December 2026 dry run the terms existed only as notes, with no tie to the decision rules the
  pilot was meant to settle.
- **The fix:** one new artifact in rapid-validation, the pilot agreement. It is designed like any
  other experiment (hypothesis, experiment, decision rule), saved at one fixed path, and covered
  by the format check when present. The skill drafts it. The person agrees it with the partners,
  with Legal & Compliance on the terms.
- **Decided, 21 December 2026:** (a) on P1 to P8.
- **Next:** [section 4](#4-implementation-plan) is the work, in order.

---

The maintainers' record for activity 11.01 (agree the pilot with design partners). It sits next
to the [Validate catalog](validate.md) and the [artifact review](validate-artifacts.md) and uses
the catalog's activity identifiers. Like them, it is for maintainers: skills describe this in plain
language and never cite the identifiers or this document.

**Status: accepted, 21 December 2026. P1 to P8 decided: (a) on each.**

## 1. As-is

| Where | What it says about pilots |
|---|---|
| `validate.md`, stage 11 | 11.01 agree the pilot (rapid-validation; Legal & Compliance on the terms). 11.02 run it and 11.03 review it belong to pilot-management, which is planned. |
| `aipos-rapid-validation/SKILL.md` | The description lists pilots, including one a canvas calls for. The pilot stage is "agreeing a pilot with design partners, designed like any other experiment". The menu has no pilot item and the Step 3 table no reference. |
| `aipos-solution-framing/SKILL.md` | A canvas recommends Proceed, Pivot or Park. Designing or running the pilot it calls for belongs to rapid-validation. |
| `references/viability-brief.md` | A canvas Proceed is cited as the brief's origin, never as its answer. |
| `references/evidence-base.md` | Items a pilot would settle already exist: unverified claims (`U`) and contradictions (`C`). The "Validation work completed" table has no pilot row. |
| `references/record-writeback.md` | Fixed paths for the four Validate outputs. None for a pilot. |
| `scripts/check_validate_artifacts.py` | Checks the four outputs. It ignores any other file in the folder. |

## 2. Gaps

| # | Gap |
|---|---|
| G1 | No artifact: the person asking for a pilot agreement gets nothing to follow, so the terms stay as notes. |
| G2 | No tie: nothing says which assumption each success criterion settles, or what happens if it is missed. A pilot that cannot fail settles nothing. |
| G3 | No limits: nothing stops a draft from inventing terms (price, data retention, liability) or from reading as agreed. |
| G4 | No home: no fixed path, no attachment name, and no to-do. |

## 3. Decisions

Decided 21 December 2026: (a) on every row.

| # | Question | (a) decided | (b) | (c) |
|---|---|---|---|---|
| P1 | **Place in the menu.** | Item **8, Pilot agreement**, under "Will the solution actually solve it?". The existing numbers don't change. Routing rows: "we have design partners ready to try it" and "the canvas says run a pilot". | A new group, "Pilot", after "Is it feasible and economic?". | A section inside the demand-test reference. |
| P2 | **Sections.** | Evidence base header (with a mandate cost line) · Hypothesis · Partners and why them · Scope: in and out · Success criteria and decision rule · Duration · Data terms · Exit terms · Open terms · What this can't prove. Every section is required, even when it says "none". | The ticket's six only (selection, scope, success criteria, duration, data, exit). | (a) plus commercial terms: price, discount, conversion. |
| P3 | **What "tied to a decision rule" means.** | Each row of the success-criteria table names what it settles (an evidence base `U` or `C` number, or one of the three Validation Decision questions when there is no evidence base) and gives a measure, a strong and a weak threshold, and the action for each reading. The thresholds are set before the pilot starts. At least one action is to stop. | One decision rule for the whole pilot, as the demand test has. | Free text, checked by evals only. |
| P4 | **Agreed or not.** | The skill writes **Status: Draft for agreement**. It changes the status only when the person says the pilot was agreed: "Agreed with <partner> on <date>, as stated by <person>". It never writes legal clauses or signature blocks. The data and exit terms are marked for Legal & Compliance. | The skill never changes the status; the person edits the file. | No status line. |
| P5 | **Several partners.** | One agreement per opportunity. A "Partners" table holds a row per partner, and the terms that differ by partner are columns in it. | One file per partner, `pilot-agreement-<partner>.md`. | One file, with no per-partner terms. |
| P6 | **Where it is saved.** | `validation/<opportunity>/pilot-agreement.md` in the spec repo. Tracker attachment name `<record>-pilot-agreement.md`. Writeback to-do: **yes**, "agree the terms with <partners> and Legal & Compliance by <date>". The evidence base's "Validation work completed" table gains a Pilot row. | The spec-repo path only, with no to-do. | Tracker only. |
| P7 | **The format check.** | Optional document: when `pilot-agreement.md` is present, the check requires its headings, at least one success-criteria row, and an action for both thresholds in every row. Its `U`, `C` and `E` citations must be defined in the evidence base, under the existing citation rule. | Headings only. | Not checked. |
| P8 | **Where it starts and where it stops.** | A canvas Proceed that recommends a pilot is cited as the agreement's origin, never as a GO. A pilot longer than the mandate's horizon, or than its remaining budget, is reported on the mandate cost line and never refused. Running and reviewing the pilot stay with pilot-management (planned). A paid pilot's price is an open term that points to the willingness-to-pay work. | As (a), but refuse a pilot that doesn't fit the mandate. | As (a), and also draft the mid-pilot review. |

No engine or GovKit change is needed: the agreement lives in the repository only.

## 4. Implementation plan

Each work item is one commit on `feat/ai-987-pilot-agreement`. There is one pull request at the
end, and the work is released as plugin 1.21.0.

| # | Work item | Files | Done when |
|---|---|---|---|
| 4.1 | This record (AI-1100), linked from `validate.md` at 11.01. | This file, `validate.md`. | P1 to P8 are decided. Done. |
| 4.2 | **Evals first** (AI-1101). New rapid-validation cases, with synthetic fixtures. They check that: every criterion is tied (P3); unknown terms are left open (P4); the agreement is never called agreed (P4); a long pilot is flagged (P8); a canvas origin is cited and not treated as a GO (P8). | `RV/evals/evals.json` | `run_evals.py` lists them. |
| 4.3 | **The reference and the menu** (AI-1102). | New `RV/references/pilot-agreement.md`. `RV/SKILL.md`: menu, routing and Step 3 table. `RV/README.md`. `RV/references/evidence-base.md`: the Pilot row. | The 4.2 cases can be met by following the reference. |
| 4.4 | **Path and check** (AI-1103). | `RV/references/record-writeback.md` (path, attachment, to-do). `validate-artifacts.md` (the path list). `RV/scripts/check_validate_artifacts.py`, `tests/test_validate_artifacts.py` and fixtures. | Each new rule has a failing fixture; pytest is green. |
| 4.5 | **Release** (AI-1104). | `plugin.json` 1.21.0; `docs/rollout.md`. | The PR is open and CI passes. |

`RV` is `plugins/aipos/skills/aipos-rapid-validation/`.

## Keeping this document current

Update the status line when P1 to P8 are decided. Update section 1 in the same pull request as
any change to the files it describes.
