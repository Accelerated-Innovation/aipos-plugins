# Validate phase: the artifacts and who owns each section

## TL;DR

- **What:** Validate ends with four documents: the evidence base, the viability brief, the
  commitment package and the Development handoff. Today the same content (open questions, excluded
  scope, the commitment package itself) is written in two of them, and the Development handoff
  has no format at all.
- **The fix:** each section has one home. The others point to it and do not copy it. Each
  document gets its own file at a fixed path in the spec repo, and a small check keeps it that way.
- **Decided (14 December 2026), nothing left open:**
  1. The one-home rule is accepted (C1), and C2–C8 follow from it.
  2. The paths `validation/<opportunity>/…` are accepted (C10).
  3. feature-create writes the Development handoff, not rapid-validation and not
     design-governance (C9).
  4. The format check goes ahead as proposed (C11).
- **Next:** build it. [Section 4](#4-implementation-plan) is the work, in order.

Sections 1 to 3 are the record of the review. Section 4 is what to build.

---

The maintainers' review of the documents the Validate phase hands on. It sits next to the
[Validate catalog](validate.md) and uses its activity identifiers. Like the catalog, it is for
maintainers: skills name these documents in plain language and never cite the identifiers.

It has four parts, to be read in order:

1. [**As-is**](#1-as-is-what-the-skills-produce-today): what the skills produce today, section
   by section, with the file that defines each.
2. [**Problems found**](#2-problems-found): where those formats overlap or leave a gap, with the
   evidence from the 3 December 2026 dry run.
3. [**Proposed changes**](#3-proposed-changes): each change on its own, so each can be accepted
   or rejected separately.
4. [**Implementation plan**](#4-implementation-plan): the accepted changes as ordered work items.

**Status: accepted, 14 December 2026. Ready to build.** In sections 1 to 3, paths are relative to
`plugins/aipos/skills/aipos-rapid-validation/`. Section 4 gives paths from the repository root.

## 1. As-is: what the skills produce today

The Validate phase ends at 12.05 to 12.07. Four outputs are named there: the evidence base, the
viability brief, the commitment package and the Development handoff. Today one skill,
rapid-validation, defines the first three. No skill defines the fourth.

### Evidence base

There is no evidence-base document. The evidence base exists in two forms:

| Form | Sections | Defined in |
|---|---|---|
| A header at the top of **every** artifact the skill writes | Source · what's backed · what isn't · mandate ledger · provenance key ([E] / [I] / [A]) | `references/evidence-intake.md`, "The evidence-base header" |
| A section inside the viability brief | The header · mandate cost · "Validation work completed" table (artifact, done, result, budget used, against the mandate) | `references/viability-brief.md`, "Output template" |

### Viability brief

Defined in `references/viability-brief.md`, "Output template". Sections, in order:

1. Validation Decision recommendation: GO / NO-GO / REVISE · decides · authority · origin
2. Summary paragraph
3. Evidence base (as above)
4. The three questions: answer, confidence and "what would change this" for each
5. Gap and risk log: gap or risk · impact if wrong · status · owner
6. Output quality summary
7. Recommended MVP scope: in · out · why this line
8. Handoff to Build-to-Earn
   - **GO: proposed commitment package**, with every field of the commitment package below
   - **Supporting inputs** (NO-GO or REVISE): problem statement · MVP scope · evaluation
     criteria · guardrail requirements · architecture and data constraints
   - What this package retires
9. If NO-GO or REVISE: what we learned · what would have to be true to revisit · where the
   evidence goes

### Commitment package

Defined twice: as a subsection of the viability brief template (8 above) and in `SKILL.md`,
"The commitment package". Fields:

| Field | Holds |
|---|---|
| State | Prepared / awaiting decision / approved; the skill only ever produces *prepared* |
| Opportunity, decision thread, evidence | References, copied exactly |
| Selected Rules and scenarios | `<source-key>/<feature-key>#rule:<slug>` / `#scenario:<slug>` |
| Immutable source revision | A commit SHA, never a branch |
| Exclusions and reasons | Behavior considered and not selected |
| Unresolved register | Each open question: blocking or not, why, what would settle it |
| Contradictions and unverified claims | Carried as they are, not resolved |
| Commitment readiness | Not ready while blocking items remain |
| Authority and next action | The three states, stated conditionally |

### Development handoff

No skill defines it. The lifecycle model assigns it to two activities in the same stage:

| Lifecycle activity | Skill | Status |
|---|---|---|
| PD-9.6 Assemble the Development handoff package (Product Manager, with the Design lead and Architect) | design-governance | Not built |
| VA-9.7 Hand off to Accelerated Development | stage-gate | Not built |

Both are now part of 12.06 and 12.07 in the catalog. PD-9.6 carries a Design prefix because it
came from the Design part of the lifecycle model, but it runs at the end of Validate, beside the
commitment package (VA-9.4). The nearest thing to a handoff today is the brief's "Supporting
inputs" list.

### Where they are written

There are no fixed paths. `references/record-writeback.md` names files for a tracker attachment
as `<record>-<artifact>.md` (for example `opp2-viability-brief.md`), and the skill otherwise
writes a working file wherever the product manager asks. The dry run used plain names in one
folder per step.

## 2. Problems found

From the 3 December 2026 dry run (outputs V29 to V35) and the templates above.

| # | Problem | Evidence |
|---|---|---|
| P1 | **The commitment package has two templates.** The brief template contains the whole package, and `SKILL.md` defines it again. | Both in section 1. In the dry run the package was written as its own file and the brief linked to it, which the template does not describe. |
| P2 | **The same open questions are in two lists.** The brief's gap and risk log and the package's unresolved register both record them, worded differently. | The retention period and the brief's delivery channel are gap log rows 2 and 3, and register rows 1 and 2. A third copy sits in each feature package's own register. |
| P3 | **Scope left out is recorded twice.** The brief's "Out" and the package's exclusions both list it. | The Integration and Experience stages and the AIPOS Agent appear in both, with different reasons. |
| P4 | **Contradictions and unverified claims can be in both.** The brief and the package each carry them. | Required in the package by `SKILL.md`; the brief's three questions carry the same claims. |
| P5 | **The evidence ledger has no single home.** Every artifact repeats the header, and the brief adds the "Validation work completed" table. | The dry run wrote a standalone `evidence-base.md` at the start (V01) that no template describes. |
| P6 | **Two activities assemble a handoff at the same gate.** PD-9.6 (design-governance) and the commitment package (rapid-validation) each package the work for Development, with no agreed split. | Raised in the dry run's step cards, and still open. |
| P7 | **The Development handoff has no template.** Development has no agreed document to start from. | Section 1. The dry run marked this step as a gap. |
| P8 | **There are no fixed paths.** Every Validate artifact is checked into the spec repo, so the check-in script and the graph need to know where to find each one. The commitment package also binds a commit SHA, so its features must be in the repo before the gate. | The dry run created a spec repo to get a SHA. |

## 3. Proposed changes

Each change is independent unless it says otherwise. *Fixes* names the problems it addresses.

| # | Change | Fixes | Why |
|---|---|---|---|
| C1 | **One owner per section.** Each section lives in exactly one artifact. Another artifact that needs it points to it by path (and to an item by its number, see C4) and never restates it. | P1–P4 | Two copies drift apart, and both look authoritative. |
| C2 | **The commitment package is its own file, with one template.** The brief's GO branch becomes a one-line pointer to it. `SKILL.md` keeps the rules for assembling it and points to the template. | P1 | What the dry run already did by hand. |
| C3 | **The evidence base is its own file**, opened when Validate starts and kept current through 12.05. It holds the header, the mandate ledger, "Validation work completed", and the results and evidence log. The brief points to it. Study artifacts (interview guide, spike plan and the rest) keep their own header. | P5 | 12.05 already names a "results and evidence log", and the dry run wrote one. |
| C4 | **Numbered items.** Findings `E1`, contradictions `C1`, unverified claims `U1`, risks `R1` and open questions `Q1` are numbered in the document that owns them, so others cite the number instead of copying the text. | P2, P4 | Without numbers, the only way to refer to an item is to restate it. |
| C5 | **Open questions about the selected behavior live only in the package's register.** The brief's gap and risk log keeps evidence gaps and accepted risks, and cites `Q` numbers for the rest. | P2 | Needs C1 and C4. |
| C6 | **Scope at two levels.** The brief recommends scope in capability terms; the package lists the exact Rules and scenarios and their exclusions. An exclusion reason may cite the brief but does not repeat it. | P3 | They answer different questions, so both stay, without copying each other. |
| C7 | **Contradictions and unverified claims live in the evidence base.** The package cites the `C` and `U` numbers that bear on the selection. | P4 | Needs C3 and C4. The package still carries contradicting evidence, by reference. |
| C8 | **A Development handoff template**, written only on GO, by feature-create (see C9): the recorded decision · an index of the Final Build Spec (paths to each feature package, design, architecture, non-functional and security sections) · changes since the Preliminary Build Spec · evaluation criteria and guardrails · architecture and data constraints · open questions carried, by `Q` number · owners. The brief's "Supporting inputs" move here. | P7 | Gives Development one starting document. |
| C9 | **Decided: feature-create writes the Development handoff.** rapid-validation stops at the commitment package and adds nothing more. After the decision is recorded, feature-create in baseline mode materializes the approved feature packages and writes `development-handoff.md` beside them, pointing to the package rather than copying it. When design-governance (PD-9.6) exists, it adds the design, architecture and security sections to the same file; it does not own it. Baseline mode reads an approved baseline that no skill writes today, so defining it is the follow-up. | P6 | Decided 14 December 2026. It keeps rapid-validation to its job, needs no unbuilt skill, and makes the handoff the package that is checked into the repo. Options (a) and (b) are withdrawn. |
| C10 | **Fixed paths** in the spec repo, beside `features/`: `validation/<opportunity>/evidence-base.md`, `viability-brief.md`, `commitment-package.md` and `development-handoff.md`. `<opportunity>` is the opportunity's slug. Feature packages stay under `features/`. The tracker attachment names in `record-writeback.md` stay as they are. | P8 | The check-in script and the graph need fixed paths. |
| C11 | **A format check**, run in CI and by the skill, that fails when: an artifact is missing from its path; a required heading is missing; a heading owned by one artifact appears in another; a selected Rule or scenario is not a qualified reference, or the revision is not a full SHA; an `E`, `C`, `U`, `R` or `Q` number is cited but not defined; a package or handoff exists beside a NO-GO or REVISE brief. It checks structure only. | P1–P5, P8 | Keeps the agreement from drifting. Needs C1, C10, and C4 for the numbered checks. |

### Decisions

All recorded on 14 December 2026.

| Change | Decision |
|---|---|
| C1–C8 | Accepted |
| C9 | Decided: feature-create writes the handoff |
| C10 | Accepted |
| C11 | Goes ahead as proposed; C1, C4 and C10 are accepted |

### Target state

| Artifact | Owns | Points to |
|---|---|---|
| Evidence base | Header · mandate ledger · validation work completed · findings `E` · contradictions `C` · unverified claims `U` | Study artifacts |
| Viability brief | Recommendation · summary · the three questions · gap and risk log `R` · output quality · MVP scope (capabilities) · NO-GO / REVISE learning | Evidence base; commitment package on GO |
| Commitment package | State and readiness · bindings and revision · selected Rules and scenarios · exclusions · unresolved register `Q` · authority and next action | Evidence base (`C`, `U`); feature packages |
| Development handoff | Decision · Final Build Spec index · changes since the Preliminary Build Spec · evaluation criteria and guardrails · constraints · owners | Commitment package (`Q`); feature packages; evidence base (`E`) |

Each artifact's template is written to this table (section 4).

## 4. Implementation plan

Two features. **This feature** (AI-961, released in plugin 1.16.0 and 1.16.1) delivers the
formats, paths and check: C1–C8, C10 and C11. **A follow-up feature** (AI-1073) delivers the step
from the recorded decision to the repository: what C9 decided. This feature came first; the
follow-up depends on its templates.

### Rules that apply to every work item

- **Plugin files never cite this document**, nor its identifiers: P1–P8, C1–C11, VA-9.x,
  PD-9.x, or 12.0x. Skills name the artifacts in plain language. Item numbers inside the
  artifacts (`E1`, `C1`, `U1`, `R1`, `Q1`) are part of the artifact format, not citations of this
  document; the letter `C` in an artifact means a contradiction, not a change here.
- **Keep what already holds.** The commitment package's existing rules (qualified references, a
  full SHA, the three states, *prepared* only, blocking versus not blocking, never invent a value)
  stay word for word in meaning. This work moves sections; it does not weaken a rule.
- **Each section is written once.** Where a template needs content another artifact owns, it
  gives the path and the item number, never the text.
- Follow `CONTRIBUTING.md`: bump the plugin version and keep `pytest`, `claude plugin validate` and
  the version-bump check green.

### This feature: formats, paths and the check

All paths from the repository root. `RV` is `plugins/aipos/skills/aipos-rapid-validation`; `FC`
is `plugins/aipos/skills/aipos-feature-create`.

| # | Work | Files | Done when |
|---|---|---|---|
| 4.1 | **Evidence-base template** (C3, C4, C7). Sections: the header (source · what's backed · what isn't · provenance key) · mandate ledger · validation work completed · results and evidence log, one finding per item `E1…` · contradictions `C1…` · unverified claims `U1…`. Opened when Validate starts, kept current through the evidence step. | New `RV/references/evidence-base.md`. Edit `RV/references/evidence-intake.md`: study artifacts keep their own five-line header, whose Mandate line is a snapshot as of that artifact; the running ledger, "validation work completed" and the `E`/`C`/`U` items live only in the evidence base. | No other template defines the ledger, the work-completed table, or `E`/`C`/`U` items. |
| 4.2 | **Commitment-package template** (C2, C5, C7). Sections: state and readiness · bindings (opportunity, decision thread, evidence, by reference) · immutable source revision · selected Rules and scenarios (qualified references) · exclusions with reasons · unresolved register `Q1…` (blocking or not, why, what would settle it) · contradictions and unverified claims that bear on the selection, by `C`/`U` number · authority and next action. | New `RV/references/commitment-package.md`. Edit `RV/SKILL.md`, "The commitment package": keep the assembly rules, point to the template for the format, and remove the field list it duplicates. | The package is defined in one template; `SKILL.md` holds rules only. |
| 4.3 | **Viability brief, trimmed** (C1, C5, C6). Evidence base section → a one-line pointer to the evidence base, written as a plain line, not a heading. Gap and risk log → evidence gaps and accepted risks as `R1…`; open questions about selected behavior cited by `Q` number only. MVP scope → capability level (in · out · why this line). Handoff on GO → one line pointing to the commitment package. "Supporting inputs" → removed (they move to the handoff, 4.4). | Edit `RV/references/viability-brief.md`. | The brief restates nothing the evidence base or package owns. |
| 4.4 | **Development-handoff template** (C8). Written only on GO. Sections: the recorded decision · Final Build Spec index (path to each feature package; design, architecture, non-functional and security sections) · changes since the Preliminary Build Spec · evaluation criteria and guardrails · architecture and data constraints · open questions carried, by `Q` number · owners. Design, architecture and security sections may read "not yet supplied" until design-governance exists. | New `FC/references/development-handoff.md`. No step uses it until the follow-up feature. | The template exists and matches the target-state table. |
| 4.5 | **Fixed paths** (C10). In the spec repo, beside `features/`: `validation/<opportunity>/evidence-base.md`, `viability-brief.md`, `commitment-package.md`, `development-handoff.md`. `<opportunity>` is the opportunity's slug. Feature packages stay under `features/`. Tracker attachment names are unchanged. *Added by AI-987: an optional `pilot-agreement.md` beside them, also checked when present ([agreeing the pilot](validate-pilot-agreement.md), P6 and P7).* *Added by AI-989: an optional `eval_criteria.yaml` and `conformance.md` for an AI product, the conformance check checked when present ([AI evaluation and risk-tier conformance](validate-risk-tier-conformance.md), R9).* | Edit `RV/SKILL.md` Step 4 and `RV/references/record-writeback.md` to name these paths as the spec-repo destination, and the templates' headers to state their path. | Every Validate artifact names one fixed path. |
| 4.6 | **Format check** (C11). Structure only. Fails when: an artifact is missing from its path (the handoff is never required, because it follows a recorded decision the check cannot see); the brief does not state exactly one decision; a required heading is missing; a heading owned by one artifact appears in another (pointers are plain lines, so they never trip this); a selected Rule or scenario is not a qualified `<source-key>/<feature-key>#rule:<slug>` or `#scenario:<slug>` reference; the revision is not a full commit SHA (40 hexadecimal characters, or 64 in a SHA-256 repository); an `E`, `C`, `U`, `R` or `Q` number is cited but not defined in its owning artifact (a number after a feature key, such as a feature package's own `U1`, or after a year is not a citation); a package or handoff sits beside a NO-GO or REVISE brief. Input: the path to `validation/<opportunity>/`. Output: findings and a non-zero exit on any failure. Standard library only. | New `RV/scripts/check_validate_artifacts.py`. New `tests/test_validate_artifacts.py`, with fixtures under `tests/fixtures/validate_artifacts/`: one passing set and one failing case per rule. Edit `RV/SKILL.md` Step 4: run the check after writing to the spec repo, and report its findings. | Each rule has a failing fixture; the passing set passes; `pytest` is green. |
| 4.7 | **Evals.** Update any case in `RV/evals/evals.json` and `RV/evals/files/` that expects the old brief layout (the package inside the brief, the evidence header in the brief). Add one case: on GO, the brief points to the package and does not contain it. | `RV/evals/` | `tests/test_eval_cases.py` passes. |
| 4.8 | **Release.** Minor bump in `plugins/aipos/.claude-plugin/plugin.json`. Add an *Updating to X.Y.0* section to `docs/rollout.md`: the four artifacts now have fixed spec-repo paths, the package is its own file, and the brief no longer carries it. Update sections 1 and 3 of this document only if the build departs from them. | `plugin.json`, `docs/rollout.md` | CI is green. |

### Follow-up feature: from the decision to the repository (C9, AI-1073)

The handoff is written only after a GO is recorded, so this waits for the feature that records the
validation decision (AI-985). The route without the graph (5.3) does not, and can be built first.

| # | Work | Done when |
|---|---|---|
| 5.1 | **Define the approved baseline.** *Moved to AI-985, which writes the contract when it records the decision ([recording the Validation Decision](validate-commitment-record.md), C4).* feature-create's baseline mode reads `commitments/<key>/contract.json` (GovKit's name for the file once called `baseline.json`), which nothing writes and nothing defines. Give `commitment-package.md` machine-readable frontmatter (opportunity, selected references, revision, state), and define `contract.json` as derived from it when an accountable person's decision is recorded. The skill still never writes *approved*. Document the format in `plugins/aipos/references/spec-identifiers.md` or a new shared reference. | The format is defined in one place; a test parses a fixture. |
| 5.2 | **Baseline mode writes the handoff.** After it writes the feature packages, baseline mode writes `validation/<opportunity>/development-handoff.md` from the 4.4 template, pointing to the package, the feature packages and the evidence base. | `FC/SKILL.md` baseline mode has the step; an eval covers it. |
| 5.3 | **Without the graph.** When no Product Definition Graph is connected, opportunity and baseline modes read `validation/<opportunity>/` from the repository instead. Build the graph route first, then confirm the file route produces the same package. | Both routes are covered by an eval. |
| 5.4 | **Release**, as in 4.8. | CI is green. |

### Out of scope here

- design-governance, and the design, architecture and security sections it will add to the
  handoff.
- Prototype creation through a design tool's MCP server, and how its result returns to the
  graph. Tested separately; when it lands, the prototype's location is recorded as an `E` item
  in the evidence base.

## Keeping this document current

- When a template changes, change this document in the same pull request, and the format check
  with it.
- Plugin files never cite this document or its identifiers. Skills name the artifacts in plain
  language.
