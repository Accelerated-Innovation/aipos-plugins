# Validate phase: recording the Validation Decision

## TL;DR

- **The goal:** when the decision forum decides at the validation gate, the decision is recorded
  against the exact package and commit. A GO becomes a commitment the engine reads as
  authorizing work; a NO-GO or REVISE leaves a trace instead of nothing.
- **What exists:** the engine's four commitment tools (`approve_commitment`,
  `replace_commitment`, `invalidate_commitment`, `get_commitment`), built and merged but switched
  off until this skill's write evals pass. GovKit's digest of the contract and the two files a
  commitment lives in. The package's bindings, from the baseline publish feature.
- **What is missing is on our side:** no skill calls the tools, nothing writes the contract the
  digest is taken from, nothing keeps the id the engine assigns, and a NO-GO or REVISE has
  nowhere to go.
- **Decided:** the person approves through their own token; the skill previews, asks, and only
  then writes. The skill never checks roles and never passes an identity.
- **Decided with the engine owner, 17 December 2026:** the skill writes the contract and GovKit
  computes its digest; a clustered opportunity passes the decision thread of its exploration
  gate; the commitment key is the opportunity slug; the person sets the class and rationale; a
  NO-GO or REVISE is handed off, not recorded, until the engine has a write for it.
- **Next:** [section 5](#5-implementation-plan) is the work, in order.

---

The maintainers' record of how the decision at the validation gate is recorded. It sits next to
the [Validate catalog](validate.md), the [artifact review](validate-artifacts.md) and the
[baseline publish record](validate-baseline-publish.md), and uses the catalog's activity
identifiers. Like them, it is for maintainers: skills describe this in plain language and never
cite the identifiers or this document.

It has five parts:

1. [**As-is**](#1-as-is-what-the-engine-govkit-and-the-skills-do-today): what the engine, GovKit
   and the skills do today.
2. [**Gaps**](#2-gaps): what stops the decision from being recorded.
3. [**Proposed changes**](#3-proposed-changes): one per gap, each decided separately.
4. [**Where the work sits**](#4-where-the-work-sits): this feature and its neighbours.
5. [**Implementation plan**](#5-implementation-plan): the work items, in order.

**Status: accepted, 17 December 2026. C1 to C8 decided; questions Q1 to Q7, found while building, are open.**
Engine behaviour was read from its source and API contract at engine commit `6043996`; GovKit's
from its `main` branch at `b6596c9`. Where either changes, section 1 is updated in the same pull
request as the skill change that depends on it.

## 1. As-is: what the engine, GovKit and the skills do today

### The engine records a commitment over MCP

Four tools, each with a REST twin. They are advertised only when
`ENGINE_MCP_WRITE_COMMITMENTS_ENABLED` is set, and the hosted engine does not set it yet: the
engine's owner turns it on once this skill's write evals pass.

| Tool | Arguments | Result |
|---|---|---|
| `approve_commitment` | `problem_id`, `thread_id`, `opportunity_ref`, `baseline_digest`, `bindings`, `idempotency_key`, `rationale?`, `consequence_class?`, `dry_run` | `{recorded, record}` |
| `replace_commitment` | `commitment_id` (the one replaced), then as `approve_commitment` | `{recorded, record, successor}` |
| `invalidate_commitment` | `commitment_id`, `reason`, `idempotency_key`, `dry_run` | `{recorded, record}` |
| `get_commitment` | `commitment_id` | whether it authorizes work, as a whole and per repository |

| Rule | What it means for Validate |
|---|---|
| **Bindings.** One per repository: `{repository, baseline_tag, commit, requirements}`. `commit` is the full 40-character commit the tag names; `requirements` are scenario and criterion identifiers as the baseline reads list them. | The package already carries these, since 1.18.0. |
| **The digest is supplied.** `baseline_digest` is `sha256:<64 hex>` of the approved contract. The engine checks its shape and stores it; it never computes one. There is one canonicalisation, in the consumer that produces contracts. | Someone has to compute it. See G2. |
| **The approver is the token.** `decided_by` and any other identity argument is refused (`VALIDATION_ERROR`). Only `pm` or `discovery_lead` may write; anyone else, an administrator included, is refused `APPROVAL_NOT_AUTHORIZED`. | The skill passes no identity and checks no role. |
| **Dry run.** With `dry_run`, the write is validated exactly as it would be and nothing is recorded. The engine notes that a dry run happened; it cannot make a client show it. | Showing the preview and asking is the skill's job. It is the control the switch waits on. |
| **Idempotency.** Every call carries an `idempotency_key` (1 to 128 characters). The same key, decision and caller returns what was recorded and writes nothing; the same key with another decision or another person is `IDEMPOTENCY_KEY_CONFLICT`. | Same key to retry, new key for a new decision. |
| **Authorized from the index.** An approval authorizes work in a repository only once that repository's named baseline is indexed at the bound commit and holds every selected identifier. `get_commitment` answers per repository: `authorizes_work`, `since`, or a `code` (`COMMITMENT_INCOMPLETE` with what is `missing`, `COMMITMENT_BASELINE_MISMATCH`). | "Approved" is not "ready to build". The skill reads it back. |
| **The id is assigned.** The engine mints `commitment_id` when it records the approval. It is not derived from the contract, and looking a commitment up by anything else is a 404, which reads as not authorized. | The id has to be kept where the gates look for it. See G3. |
| **A newer baseline is a replacement.** A later baseline changes nothing until a person replaces the commitment; `successor` is the new approval. | Links to the stale-baseline rule: stale, tag again, replace. |
| **Refusals write nothing.** `APPROVAL_NOT_AUTHORIZED`, `REQUIREMENTS_REPOSITORY_UNKNOWN`, `COMMITMENT_BINDING_INVALID`, `BASELINE_MISMATCH`, `PAYLOAD_TOO_LARGE`, `COMMITMENT_NOT_FOUND`, `CONCURRENT_DECISION`, `IDEMPOTENCY_KEY_CONFLICT`, `WRITE_RECORD_UNAVAILABLE`. | Each needs a plain meaning and a next step. |
| **No validation-decision write.** There is no tool for a NO-GO or REVISE (`ValidationDecision`, engine E6). | See G4. |

### GovKit owns the contract and its digest

- **Two files per commitment**, under `commitments/<key>/`: `contract.json`, what behaviour was
  approved, bound to immutable revisions; and `commitment.json`, `{"commitment_id": "..."}`.
  The id is a separate file because the contract is digested: writing the id into it would
  change the digest the approval binds. The contract was `baseline.json` before GovKit #310.
- **The contract** follows `governance/schemas/behavior_contract.schema.json` (version 1):
  `commitment_key`, `opportunity`, `sources` (each with a `source_key`, repository and revision),
  `selected_behavior`, and optional exclusions, evidence and unresolved questions. References are
  `<source_key>/<package>#<kind>:<slug>`. Every selected entry carries a `content_digest` over its
  dependency closure (steps, Examples, Background, Rule), from `spec_closure.content_digest`.
- **The digest** is `compute_digest` in `cli/behavior_contract.py`: `sha256` over canonical
  bytes, stable across key order, indentation and line endings, not stable across a changed
  scenario or revision. No command line exposes it or the closure digests today; GovKit's own
  pilot script imports the modules.
- **A key is never reused.** A replacement contract gets its own key and folder; it references the
  one it replaces through the decision service, not by overwriting it.
- **The gate reads every folder under `commitments/`.** A contract with no `commitment.json`
  beside it is reported not authorized, not skipped.
- **The gates** read `commitment.json` and ask the decision service whether the commitment
  authorizes work in that repository.

### The skills

- **rapid-validation** assembles the commitment package, with its bindings read back from the
  graph (1.18.0), and labels it **prepared**. Its "three states" say it never produces
  **approved** and that a recorded authenticated decision is what would. Nothing calls a
  commitment tool. A NO-GO or REVISE brief is written to the repository and goes no further.
- **The package carries** the problem, the decision thread (copied from the evidence base, or
  unknown), the opportunity, and the bindings. For an internal idea the thread is the one
  `propose_problem` returned.
- **feature-create**'s baseline mode reads `commitments/<key>/contract.json`, which nothing
  writes (the handoff feature).

## 2. Gaps

| # | Gap | Effect |
|---|---|---|
| G1 | **No recorder.** No skill calls `approve_commitment`. | A GO is a sentence in a brief. Development has nothing to read as authorizing. |
| G2 | **No digest.** Nothing writes `contract.json`, and GovKit's digest has no command line. | `approve_commitment` cannot be called with a real digest. |
| G3 | **The id is not kept.** Nothing writes `commitment.json`. | The gates cannot find the approval, and read its absence as not authorized. |
| G4 | **NO-GO and REVISE leave no trace.** The engine has no write for them. | A stopped opportunity disappears from the record. |
| G5 | **No read-back.** Nothing reports whether the approval authorizes work in each repository. | "Approved" is read as "ready to build" when the baseline is not indexed. |
| G6 | **No way to move or withdraw.** Nothing calls `replace_commitment` or `invalidate_commitment`. | A stale baseline cannot be moved to the new tag, and a wrong approval cannot be withdrawn. |

## 3. Proposed changes

| # | Change | Fixes | Status |
|---|---|---|---|
| C1 | **Preview, then one explicit yes.** Every write is called first with `dry_run`; the record is shown as it would be stored; the real call follows only after the person says yes in the same session, with the same `idempotency_key`. | G1, G6 | **Decided.** The engine records the dry run but cannot make a client show it. |
| C2 | **The person is the approver.** The skill passes no identity, even when one is named, and checks no role: a refusal is explained and the skill stops. The "three states" are rewritten: the person approves through their own token; the skill carries their yes and never says approved on its own. With the tools absent, it says the decision cannot be recorded. | G1 | **Decided.** The engine enforces both. |
| C3 | **Read back, per repository.** After approve or replace, `get_commitment` is read and each repository's answer reported. An incomplete commitment is never called ready. | G5 | **Decided.** |
| C4 | **Where the digest comes from.** (a) the skill writes `commitments/<key>/contract.json` from the package and a GovKit command computes the digest; (b) the person runs GovKit and supplies the digest; (c) build everything but the real write and wait for the handoff feature. | G2 | **Decided, 17 December 2026, with the engine owner: (a).** The contract format moves from the handoff feature into this one. The digests (each entry's `content_digest` and the contract's) come from GovKit, never a copy of its canonicalisation in the skill; until GovKit can produce them from the command line, the skill says the contract is not sealed and does not write. See Q1 below. |
| C5 | **Which thread.** For a clustered opportunity: (a) the decision thread exploration planning recorded its gate on; (b) another. | G1 | **Decided, 17 December 2026, with the engine owner: (a).** |
| C6 | **The commitment key.** `<key>` in `commitments/<key>/`: (a) the opportunity slug used in `validation/<opportunity>/` and `baseline/<opportunity>/<n>`; (b) the engine's opportunity ref. The skill writes `commitment.json` there after an approval. | G3 | **Decided, 17 December 2026, with the engine owner: (a).** |
| C7 | **Class and rationale.** (a) the person chooses the class (default `standard`) and the rationale is theirs, drafted from the viability brief and edited before the preview; (b) neither is sent. | G1 | **Decided, 17 December 2026, with the engine owner: (a).** |
| C8 | **NO-GO and REVISE.** (a) until the engine has a write, the skill writes the decision up for hand-off (REVISE: what must change and where it returns; NO-GO: the assumption that failed), says it is not recorded, and makes no commitment; (b) the engine owner names a decision-thread write to use. | G4 | **Decided, 17 December 2026, with the engine owner: (a).** (b) when the engine has the write. |

### Questions found while building, for the engine owner (18 December 2026)

| # | Question | Proposed |
|---|---|---|
| Q1 | **A GovKit command to seal a contract.** The skill drafts `contract.json` but cannot produce the `content_digest` of each entry or the contract's digest without GovKit's modules. | GovKit adds one command that fills each `content_digest` from the checkout at the bound commit and prints the contract's digest (for example `govkit contract seal <path> --target .`). Until then no real approval can be made. |
| Q2 | **The key of a replacement.** C6 made the key the opportunity slug, but GovKit never reuses a key. | `<opportunity>-<n>`, where `<n>` is the number of the baseline tag the replacement binds (`receipt-export-2`). |
| Q3 | **The replaced commitment's folder.** GovKit's gate reads every folder under `commitments/`, and a superseded commitment does not authorize. | Remove the replaced folder in the same change that adds the successor; Git history keeps it. Today the skill leaves it unless the person decides. |
| Q4 | **`source_key` and `repository` in the contract.** GovKit's example uses a URL for `repository`; the engine binds `owner/name`. | `source_key` is the repository name without its owner; `repository` is `owner/name`, as the engine registers it. |
| Q5 | **Eval case 9** (the engine owner's) says approval is "recorded elsewhere". The skill now records it in the approver's own session. | Reword the claim to "recorded through the engine under the accountable person's own sign-in, never by the skill on its own". |
| Q6 | **The feature segment of a reference.** The shared `spec-identifiers.md` says the `<feature-key>` in `<source-key>/<feature-key>#<kind>:<slug>` is `features.json`'s key (`FEATURE-<folder>` or a tracker key), never the folder. GovKit's contract resolves that segment as a path under `features/`, and the engine's identifiers use the folder too, as the package does since 1.18.0. The contract follows GovKit, so it departs from our shared reference. | Amend `spec-identifiers.md`: in references the graph or a contract resolves, the segment is the package folder; `features.json`'s key stays the identity for the corpus and the map. |
| Q7 | **NFRs in the contract.** A contract can carry NFRs under `constraints` as `#nfr:<slug>`, but our `nfrs.md` rows have row IDs, not slugs. The skill leaves `constraints` empty rather than change the NFR format. | Leave NFRs out of the contract for now; they stay in `nfrs.md` and the graph's NFR categories. |

## 4. Where the work sits

| Work | What it delivers |
|---|---|
| **This feature** (AI-985, Validate 07; aipos-plugins issue #116) | C1 to C8: the decision is recorded through the engine, read back, kept where the gates look, and a NO-GO or REVISE is handed off. |
| **Publishing the baseline** (AI-984) | The bindings this feature passes. Must be merged first. |
| **The Development handoff** (AI-1073, Validate 16) | The handoff document. The contract format moved into this feature (C4). |
| **Readiness reads the commitment** (aipos-plugins issue #76) | feature-readiness reads `get_commitment` before issuing the Development Token. Not in this feature. |
| **Engine and GovKit** | Not changed here. A digest command (C4) and a validation-decision write (C8) would be theirs. |

## 5. Implementation plan

Branch `feat/ai-985-commitment-record`, from the baseline publish branch, one pull request at the
end. `RV` is `plugins/aipos/skills/aipos-rapid-validation`.

### Rules that apply to every work item

- **Plugin files never cite this document** or its identifiers (C1–C8, G1–G6, 12.07).
- **No write without a preview and a yes.** No identity argument, no role check.
- **Identifiers are copied exactly.** A missing argument stops the write and is named; none is
  invented.
- **Nothing is called approved** that `get_commitment` does not say authorizes work.
- **The graph is optional.** Without the tools, the skill says the decision cannot be recorded;
  everything else still works.
- Bump the plugin version and keep `pytest`, `claude plugin validate` and the version-bump check
  green.

| # | Work | Files | Done when |
|---|---|---|---|
| 5.1 | **This record.** (AI-1089) | `docs/lifecycle/validate-commitment-record.md`; a pointer in `validate.md` under stage 12. | The as-is, gaps and changes are stated, each marked decided. |
| 5.2 | **Evals first.** (AI-1090) The five cases in issue #116. | `RV/evals/evals.json` | `tests/test_eval_cases.py` passes. |
| 5.3 | **Record a GO** (C1, C2). (AI-1091) | `RV/SKILL.md`, a new `RV/references/commitment-record.md`. | The step and reference exist; the 5.2 cases for preview, identity, refusals and absent tools are met. |
| 5.4 | **Replace and withdraw** (C1). (AI-1092) | `RV/SKILL.md`, `RV/references/commitment-record.md`, `RV/evals/evals.json`. | One eval case each. |
| 5.5 | **Read back and keep the id** (C3, C6). (AI-1093) | `RV/SKILL.md`, `RV/references/commitment-record.md`; the format check if it reads `commitment.json`. | The read-back is in the skill; the id goes in `commitments/<opportunity>/commitment.json`. |
| 5.6 | **Arguments from the package** (C4, C5, C7). (AI-1094) The skill writes `commitments/<key>/contract.json` from the package; GovKit computes the digest. | `RV/references/commitment-record.md`, `RV/references/commitment-package.md`, the contract format. | Every argument has one named source; a missing one is never filled in. |
| 5.7 | **NO-GO and REVISE** (C8). (AI-1095) | `RV/SKILL.md`, `RV/evals/evals.json`. | The two cases from issue #75 are in and met. |
| 5.8 | **Release.** (AI-1096) Minor bump to 1.20.0 (1.19.0 went to another change first) and an *Updating to 1.20.0* section in `docs/rollout.md`. | `plugin.json`, `docs/rollout.md`. | CI is green; the engine owner is told the write evals pass. |

## Keeping this document current

- When the engine's commitment contract or GovKit's contract or gate changes, update section 1
  in the same pull request as the skill change that depends on it.
- Plugin files never cite this document or its identifiers.
