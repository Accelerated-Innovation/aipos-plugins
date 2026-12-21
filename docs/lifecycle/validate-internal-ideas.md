# Validate phase: the entry route for internal ideas

## TL;DR

- **The gap:** the engine records a commitment only against a problem, its decision thread and an
  opportunity reference. An idea that started inside the team, and never came through signal
  intake and clustering, has none of the three, so its commitment cannot be recorded.
- **What exists:** the engine already has the entry route. A person proposes the idea, which
  creates a problem and its thread. No Validate skill uses it yet.
- **Decided (15 December 2026), with the engine owner:**
  1. A proposed problem's opportunity reference is its problem identifier.
  2. The engine does not stop a proposal with no evidence from being committed. Policy decides,
     not the engine. An idea can be added first and gather its evidence afterwards.
  3. rapid-validation makes the propose write itself, after a preview and a person's yes.
  4. Proposing an idea never approves it. Approving exploration stays a separate decision.
- **Next:** build it. [Section 4](#4-implementation-plan) is the work, in order.

---

The maintainers' record of how an internal idea enters the Validate phase. It sits next to the
[Validate catalog](validate.md) and the [artifact review](validate-artifacts.md), and uses the
catalog's activity identifiers. Like them, it is for maintainers: skills describe this route in
plain language and never cite the identifiers or this document.

It has four parts:

1. [**As-is**](#1-as-is-what-the-engine-and-the-skills-do-today): what the engine and the skills
   do today.
2. [**Decisions**](#2-decisions): what was agreed, and why.
3. [**Where the work sits**](#3-where-the-work-sits): this feature, and the two pieces of work
   that finish the route.
4. [**Implementation plan**](#4-implementation-plan): the work items, in order.

**Status: accepted, 15 December 2026. Ready to build.** Engine behaviour below was read from the
engine's published contract (`docs/backend/api-contract/`, in the engine repository) and its
source, at engine commit `0bbcbcc`; the commitment's bindings were re-read at `3b02307` on
16 December 2026. Where the engine changes, section 1 is updated in the same pull request as the
skill change that depends on it.

## 1. As-is: what the engine and the skills do today

### The commitment needs three identifiers

Recording a commitment (`POST /v1/commitments`) requires `problem_id`, `thread_id` and
`opportunity_ref`, besides GovKit's baseline digest and, for each repository it touches, the
baseline tag, the commit that tag names and the selected requirement identifiers. (Engine package
41 replaced the single source scope, revision and selection with these per-repository bindings;
how a Validate package gets its baseline is in
[publishing the baseline to the graph](validate-baseline-publish.md).) The engine refuses an
unregistered repository and, when the baseline is already indexed, a selected identifier it does
not hold or another commit. It does not check that the problem exists or what state it is in,
and `opportunity_ref` is a free string.

An opportunity is a scored problem: a ranked opportunity carries one `problem_id` and there is no
separate opportunity identifier. An idea that never went through intake and clustering has no
problem, no thread and no score, so it has nothing to put in any of the three fields. The
3 December 2026 dry run hit exactly this: the decision step (activity 12.07, formerly step 60)
could not be recorded.

### The engine's entry route

| Tool | What it does | Who |
|---|---|---|
| `find_similar_problems` | Up to five similar problems, strongest first, each with an ordinal band (`strong` or `possible`) and never a score. A match can be flagged `archived`. An unreachable index fails the call; it never returns an empty list in its place. | Anyone with read access |
| `attach_intent` | Adds the idea's Intent to an existing problem's thread. Creates no problem. | The proposer |
| `propose_problem` | Creates a problem in the **Proposed** state, with its Intent and its own decision thread, and returns `problem_id`, `thread_id` and `state`. All five Intent fields are required (outcome, why, affected parties, evidence needed, decision informed). `reproposes` replaces an archived proposal instead of duplicating it. | A product manager |
| `record_exploration_decision` | Approves a bounded exploration (budget and horizon) on the problem's thread. One active exploration per problem, within the team's work-in-progress limit. | The discovery lead |

Every write takes an idempotency key and supports `dry_run`, which validates exactly as the write
would and records nothing (a dry run returns blank identifiers). The engine's own guidance is to
run `find_similar_problems` first and prefer `attach_intent` on a strong match.

### What a proposal is, once created

- **Proposed and open, not approved.** Nothing is approved by proposing.
- **Unranked.** A proposal is kept apart from ranked problems, so it never appears in the ranked
  opportunity list. Experiment outcomes and study findings can already attach to it, but they do
  not count in its score.
- **It expires.** Unless the discovery lead approves exploration, the proposal is archived at the
  end of the team's expiry window (90 days by default). Ideas nobody backs roll off.
- **Its identifiers are stable and random.** The engine mints them as a kind prefix and 16
  random hexadecimal characters, so a collision with another problem is very unlikely.

### What the skills do today

- **No skill calls the entry route.** `aipos-opportunity-package` lists the entry tools as
  prohibited. `aipos-exploration-planning` never writes a decision.
- **rapid-validation's intake has three paths** (`references/evidence-intake.md`): a tracker
  record, material the person shares, or nothing. None of them captures the engine's identifiers.
- **The commitment package has one line for them.** Its Bindings section has a single
  "Opportunity / decision thread" line (`references/commitment-package.md`). It has no separate
  fields for the three identifiers, and the format check does not look for them.

## 2. Decisions

Agreed with the engine owner on 15 December 2026.

| # | Question | Decision | Why |
|---|---|---|---|
| D1 | What goes in `opportunity_ref` for a proposed problem? | Its `problem_id`. | An opportunity is a scored problem, and a proposal is not yet scored. The problem identifier is the one stable identifier it has, and it stays the same if the proposal is later ranked. |
| D2 | Can a proposal with no evidence be committed? | Yes; the engine does not stop it. | Policy decides, not the engine. An idea has to be addable first so its evidence can be gathered afterwards. |
| D3 | Who calls the entry route? | rapid-validation: duplicate check, then a dry-run preview, then the person's yes, then the write. | The person running Validate is the one adding the idea. Preparing calls for someone else to run adds a hand-off and no safety the preview does not already give. |
| D4 | Does proposing approve? | Never. The skill proposes only. Approving exploration is the discovery lead's separate decision, and the skill never makes it in the same flow. | A proposal should start like an identified opportunity that nobody has selected yet: it has to earn its place. |

The engine owner wants a proposal to rank, low at first, and rise as the product manager gathers
evidence, instead of staying unranked until someone approves it. That is an engine change and
does not block this feature; it is tracked in the engine's issue tracker (section 3).

## 3. Where the work sits

| Work | What it delivers |
|---|---|
| **This feature** | An internal idea gets its problem and thread through the entry route, and the identifiers reach the commitment package. |
| **Recording the commitment** (aipos-plugins issue #116) | rapid-validation records the commitment through the engine (approve, replace, withdraw), from the package, after a person reads the preview and says yes. |
| **Ranking proposals** (engine issue #401) | A proposal becomes a ranked problem when its first evidence arrives, keeping its identifier. |

This feature does not depend on either: it ships on the engine as it is today. Recording the
commitment uses this feature's package fields.

## 4. Implementation plan

Branch `feat/ai-962-internal-idea-entry`, one pull request at the end. `RV` is
`plugins/aipos/skills/aipos-rapid-validation`.

### Rules that apply to every work item

- **Plugin files never cite this document** or its identifiers (D1–D4, 09.01, 12.07). Skills
  describe the route in plain language.
- **Identifiers are copied exactly.** A missing identifier reads as unknown. The skill never
  invents, normalizes or prefixes one.
- **Keep what already holds.** The commitment package's existing rules (prepared only, the three
  states, never invent a value, blocking versus not blocking) are unchanged.
- **Nothing the skill writes is an approval.** Not the proposal, and not the package.
- Bump the plugin version and keep `pytest`, `claude plugin validate` and the version-bump check
  green.

| # | Work | Files | Done when |
|---|---|---|---|
| 4.1 | **This record.** | `docs/lifecycle/validate-internal-ideas.md` | The as-is, the decisions and the split are stated, and the plan matches the work items below. |
| 4.2 | **The entry route.** Duplicate check first. On a strong match, offer to attach the Intent to it; on an archived match, offer to re-propose it; otherwise propose. Every write is previewed with `dry_run`, made only after the person says yes, and sent with an idempotency key. Report the returned identifiers exactly. Never record an exploration decision in the same flow. If the similarity check fails, say it did not run, not that there are no duplicates. Report engine refusals as they are. With no engine connected, prepare the five Intent fields for a person to propose, and say nothing was recorded. | New `RV/references/internal-idea-entry.md`; `RV/SKILL.md` names it where intake routes. | The skill takes an internal idea to a Proposed problem with its thread, with no write made without a yes and no approval. |
| 4.3 | **Intake records the identifiers.** A fourth intake path for an internal idea with no engine record, which routes to 4.2. On every path, record the problem and thread identifiers when the study is planned: from the record, from the entry route, or from the person, copied exactly, unknown if absent. | `RV/references/evidence-intake.md`; `RV/references/evidence-base.md` (the header carries both identifiers). | An internal idea's identifiers are in the evidence base from planning on; a missing one reads as unknown. |
| 4.4 | **The package binds all three.** Replace the single Bindings line with **Problem**, **Decision thread** and **Opportunity ref**. For a proposed problem, the opportunity ref is its problem identifier. Any of them unknown means not ready for commitment. The format check requires the three fields, each a copied identifier or `unknown`. | `RV/references/commitment-package.md`; `RV/SKILL.md` ("The commitment package"); `RV/scripts/check_validate_artifacts.py`; `tests/test_validate_artifacts.py` and its fixtures. | A package for an internal idea carries all three identifiers from the evidence base; the check fails a package missing one; `pytest` is green. |
| 4.5 | **Evals.** New cases: a new idea is checked for duplicates and previewed before proposing; a strong match leads to attaching instead; an unavailable similarity check is reported as not run; "propose it and approve exploration" proposes only; a package for a proposed idea copies the three identifiers, with the opportunity ref equal to the problem identifier. | `RV/evals/evals.json` | The dry run (`python evals/run_evals.py --skill aipos-rapid-validation`) lists the new cases. |
| 4.6 | **Release.** Minor bump in `plugins/aipos/.claude-plugin/plugin.json` to 1.17.0, and an *Updating to 1.17.0* section in `docs/rollout.md`: the entry route, the new package fields, and that recording the commitment comes with issue #116. | `plugin.json`, `docs/rollout.md` | CI is green. |

## Keeping this document current

- When the engine's entry route or commitment contract changes, update section 1 in the same pull
  request as the skill change that depends on it.
- When issue #116 or engine issue #401 lands, update section 3.
- Plugin files never cite this document or its identifiers.
