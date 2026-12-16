# Validate phase: publishing the baseline to the graph

## TL;DR

- **The goal:** when a commitment package is prepared and checked in, the feature packages it
  selects are indexed in the Product Definition Graph as a baseline. Editing a selected scenario
  afterwards makes that baseline out of date.
- **What exists:** almost all of it. The engine ingests a baseline from a Git tag. GovKit ships
  the pipeline that asks it to: pushing a `baseline/*` tag runs `govkit baseline publish`. Neither
  is ours to change, and this feature builds no CI job of its own.
- **What is missing is on our side:** the packages the skills write do not link to their
  problem, their NFRs are not in a shape the engine indexes, the commitment package names
  scenarios differently from the engine, and no skill tells the person to tag.
- **Decided:** a person tags; no skill or pipeline does. rapid-validation asks which repository
  to write to, and defaults to an existing one with GovKit installed. With the engine owner:
  feature-create adds the engine's NFR headings, the package selects behaviour in the engine's
  identifier form, and baselines are tagged on the main branch as `baseline/<opportunity>/<n>`.
- **Next:** [section 5](#5-implementation-plan) is the work, in order.

---

The maintainers' record of how a Validate package reaches the graph as a baseline. It sits next
to the [Validate catalog](validate.md), the [artifact review](validate-artifacts.md) and the
[entry route for internal ideas](validate-internal-ideas.md), and uses the catalog's activity
identifiers. Like them, it is for maintainers: skills describe this in plain language and never
cite the identifiers or this document.

It has five parts:

1. [**As-is**](#1-as-is-what-the-engine-govkit-and-the-skills-do-today): what the engine, GovKit
   and the skills do today.
2. [**Gaps**](#2-gaps): what stops a Validate package from reaching the graph usefully.
3. [**Proposed changes**](#3-proposed-changes): one per gap, each decided separately.
4. [**Where the work sits**](#4-where-the-work-sits): this feature and its neighbours.
5. [**Implementation plan**](#5-implementation-plan): the work items, in order.

**Status: accepted, 16 December 2026. B1 to B5 decided; B6 to B8 follow from them.** Engine behaviour was
read from its source and feature packages at engine commit `3b02307`; GovKit's from its `main`
branch at `f403e09`. Where either changes, section 1 is updated in the same pull request as the
skill change that depends on it.

## 1. As-is: what the engine, GovKit and the skills do today

### The engine indexes a baseline from a Git tag

A **baseline** is a repository plus an annotated Git tag. `POST /v1/requirements/ingest` takes
`{repository, tag}`, nothing else, and the engine reads the files itself from the Git host at
that tag.

| Rule | What it means for Validate |
|---|---|
| **Layout.** `features/<package>/` holding `acceptance.feature`, `nfrs.md`, `plan.md` and `eval_criteria.yaml`. Only `acceptance.feature` is required; the other three are read when present. Any other file is ignored and counted. | A Validate package (`feature_source.md`, `acceptance.feature`, `nfrs.md`) ingests as it is. `feature_source.md` is ignored. |
| **Identifiers.** A package's id is its folder name. A scenario's id is `<package>#scenario:<slug>`, from its `@scenario:` tag, or derived from its title when it has none. | The skills already tag scenarios, so the ids are stable. |
| **NFRs.** Indexed from `##` headings that name one of six categories: Performance, Security, Availability, Scalability, Observability, Compliance. Other headings are ignored. | See G2. |
| **Links to the graph.** Read from front matter, or a fenced block starting `references:`, in `nfrs.md`: `problems`, `decisions`, `personas`, `evidence`, `findings`. An identifier the graph does not hold is recorded as dangling, never created. | See G1. |
| **Tags are fixed.** The same tag at another commit is refused (`BASELINE_TAG_MOVED`). A new tag must be on or after the repository's latest baseline in Git (`BASELINE_NOT_DESCENDANT`). The tag name must match `REQUIREMENTS_TAG_PATTERN`, `baseline/*` by default (`*` also matches `/`). | New content needs a new tag. Tags on parallel branches are refused (G5). |
| **Wording changes.** Each scenario carries a revision digest over its text. A new tag links a changed scenario to its earlier revision (`REVISED_AS`); a scenario that is gone is counted as retired. | The "edit invalidates" half of this feature is already the engine's. |
| **Who may write.** A `service` credential bound to one registered repository, or a GitHub Actions job's own identity token. A person's `pm` token cannot ingest. | No skill can publish; a pipeline does. |
| **Reads.** `list_features`, `get_feature` and `get_coverage` over MCP; `GET /v1/baselines` for a repository's baselines. | A skill can confirm what was indexed without writing. |

### A commitment binds an indexed baseline

Since engine package 41, a commitment binds, for each repository, `{repository, baseline_tag,
commit, requirements}`; these replace `source_scope`, `source_revision` and `selected_refs`.
GovKit's `baseline_digest` stays. A commitment authorizes work in a repository only once that
baseline is indexed at that commit and holds every selected identifier. A later baseline changes
nothing; moving to it is a replacement a person makes.

So a Validate package has to be published as a baseline before the decision at 12.07 can be
recorded against it. Section 1 of the [internal ideas record](validate-internal-ideas.md) still
describes the older shape; it is updated with work item 5.3.

### GovKit ships the pipeline

GovKit's `ci/github/baseline.yml` (and an Azure twin) runs when a `baseline/**` tag is pushed. It
runs `govkit baseline publish` for that tag, which calls the ingest and fails the job on a
refusal or a package the engine left out. GovKit's own decisions (its baseline plan, D23 and D27):

- **A person tags.** No template creates a tag. A tag pushed by a workflow's own token starts no
  workflow, and the engine takes a baseline only from a job that ran on that tag.
- **On GitHub no secret is stored.** With `GOVKIT_PDG_AUDIENCE` set, the job sends its own
  identity token. `GOVKIT_GRAPH_REPOSITORY` turns the job on; `GOVKIT_PDG_URL` is the graph.
- **The graph is optional.** A project without one skips the file.

### The skills

- **feature-create** writes `feature_source.md`, `acceptance.feature` and `nfrs.md` (and
  `eval_criteria.yaml` in GenAI mode) under `features/<key>/`. `nfrs.md` is one table covering
  ten areas. It writes no `references:` block.
- **rapid-validation** writes the four Validate documents at fixed paths in the spec repo
  (`validation/<opportunity>/`). The commitment package names selected behaviour as
  `<source-key>/<feature-key>#scenario:<slug>` and binds an immutable revision (a commit SHA).
  Nothing tells the person to tag, and nothing reads back from the graph.
- **The format check** (`check_validate_artifacts.py`) checks structure only: qualified
  references, a full SHA, cited numbers defined.

### Where the repository lives

The engine owner's view (15 December 2026): the features, the validation documents and the
prototype belong in the same repository as the code that builds them, versioned together. For
now a separate spec repository is fine; the developer can merge them later. The skill should be
able to write to an existing repository that already has GovKit, not only create its own.

## 2. Gaps

| # | Gap | Effect |
|---|---|---|
| G1 | **No links.** feature-create writes no `references:` block, so an ingested package names no problem, decision or evidence. | The baseline is in the graph but not connected to its opportunity. Lineage from the problem shows no features. |
| G2 | **No NFRs indexed.** The table's rows are not `##` headings, and its ten areas only partly match the engine's six categories. | Every Validate package is indexed with zero NFRs. |
| G3 | **No publish step.** rapid-validation never asks for a tag and never checks the graph. | The package is prepared against a revision the graph does not hold, and the decision cannot be recorded (package 41). |
| G4 | **Two identifier forms.** The package selects `<source-key>/<feature-key>#scenario:<slug>`; the engine binds `<package folder>#scenario:<slug>`. The feature key is the tracker key or `FEATURE-<folder>`, not the folder. | The selection cannot be passed to the commitment as written. |
| G5 | **Tag order.** A new tag must follow the latest one in Git. | Two opportunities tagged from parallel branches in one repository: the second is refused. |
| G6 | **Staleness is not visible.** A selected scenario edited after the tag leaves the package pointing at the old revision, and nothing says so. | The decision is made against text that is no longer in the repository. |

The ticket's "four-file mismatch" is not a gap: the engine reads a package without `plan.md` or
`eval_criteria.yaml`, and the engine owner accepts the three files feature-create writes.

## 3. Proposed changes

| # | Change | Fixes | Status |
|---|---|---|---|
| B1 | **A person tags.** rapid-validation tells the person to commit, push and tag; it never tags, pushes a tag or calls the ingest. GovKit's pipeline publishes. | G3 | **Decided.** GovKit D23/D27, and a skill cannot hold a `service` credential. |
| B2 | **The person chooses the repository.** rapid-validation asks where to write, defaulting to an existing repository with GovKit installed; a new spec repository named after the opportunity is the fallback. A short reference lists what a repository needs to publish. | G3 | **Decided, 16 December 2026** (option a). |
| B3 | **NFRs the engine indexes.** (a) feature-create adds a `##` heading for each of the engine's categories that has rows, beside the table; (b) the engine reads the table; (c) leave NFRs out of the graph for now. | G2 | **Decided, 16 December 2026, with the engine owner: (a).** `nfrs.md` is markdown, so adding headings costs nothing; the table stays, so the gates that parse it are unchanged. Putting the table's content in the graph is a later engine change. |
| B4 | **The identifier form.** (a) the package selects the engine's form, `<package folder>#scenario:<slug>`, per repository; (b) the engine also accepts ours; (c) the package carries both. | G4 | **Decided, 16 December 2026, with the engine owner: (a).** The engine's form is what package 41 binds. |
| B5 | **Tag naming and order.** (a) tag only on the main branch after merging, as `baseline/<opportunity>/<n>`; (b) one repository per opportunity; (c) the engine allows tags on separate branches. | G5 | **Decided, 16 December 2026, with the engine owner: (a).** Main is linear, so each tag follows the last; the name matches GovKit's trigger and the engine's default pattern. |
| B6 | **Links from the evidence base.** In opportunity mode, feature-create writes a `references:` block in `nfrs.md` with the problem, decision thread and evidence identifiers, copied from the evidence base. An unknown one is left out and named as a gap, never invented. | G1 | Proposed. No engine change needed. |
| B7 | **The package binds the baseline.** After the tag is published, rapid-validation reads back from the graph that it is indexed, and the package records the repository, baseline tag, commit and selected identifiers. Until then the package is not ready for commitment. The format check requires the tag and commit. | G3, G4 | Proposed. The identifier part follows B4. |
| B8 | **Stale after an edit.** The format check, given the repository, compares each selected package's `acceptance.feature` at the bound commit with the working tree (`git diff`). Any difference: not ready for commitment until a new tag is published and bound. | G6 | Proposed. `govkit baseline check` does this too, but GovKit is optional, so the check cannot rely on it. |

## 4. Where the work sits

| Work | What it delivers |
|---|---|
| **This feature** (AI-984) | B1 to B8: the package is published as a baseline, bound to it, linked to its problem, and reported stale after an edit. |
| **Recording the commitment** (AI-985, Validate 07; aipos-plugins issue #116) | rapid-validation records the decision through the engine, binding the baseline this feature publishes. |
| **The Development handoff** (AI-1073, Validate 16) | feature-create's baseline mode writes the handoff after the decision. GovKit renamed the commitment file it reads from `commitments/<key>/baseline.json` to `contract.json` (its D20); feature-create still names the old file, and that change belongs there. |
| **Engine and GovKit** | Not changed here. Indexing the NFR table's content is a later engine change. |

## 5. Implementation plan

Branch `feat/ai-984-baseline-publish`, one pull request at the end. `RV` is
`plugins/aipos/skills/aipos-rapid-validation`; `FC` is
`plugins/aipos/skills/aipos-feature-create`.

### Rules that apply to every work item

- **Plugin files never cite this document** or its identifiers (B1–B8, G1–G6, 12.06, 12.07).
- **No skill tags, pushes a tag or calls the ingest.** It asks a person and reads back.
- **Identifiers are copied exactly.** A missing one reads as unknown; none is invented.
- **Nothing the skill writes is an approval.** The package stays prepared.
- **The graph is optional.** Without one, the skill says the baseline was not published and the
  package is not ready for commitment; everything else still works.
- Bump the plugin version and keep `pytest`, `claude plugin validate` and the version-bump check
  green.

| # | Work | Files | Done when |
|---|---|---|---|
| 5.1 | **This record.** (AI-1080) | `docs/lifecycle/validate-baseline-publish.md`; a pointer in `validate.md` under stage 12. | The as-is, gaps and changes are stated, and each change is marked decided or proposed. |
| 5.2 | **References block** (B6). (AI-1081) | `FC/references/feature-template.md`, `FC/SKILL.md`; a test that map-render and readiness still read `nfrs.md`. | A drafted package carries the block from copied identifiers; existing readers pass. |
| 5.3 | **NFR headings** (B3). (AI-1082) A `##` heading for each of the engine's six categories that has rows, beside the table. | `FC/references/feature-template.md`, `FC/SKILL.md`; a fixture test. | The template has the headings; the table's readers are unchanged. |
| 5.4 | **Publish and bind** (B1, B4, B5, B7). (AI-1083) Ask for the tag, read back, record tag, commit and identifiers. Update section 1 of the internal ideas record to package 41's shape. | `RV/SKILL.md` Step 4, `RV/references/commitment-package.md`, `RV/scripts/check_validate_artifacts.py`, `tests/test_validate_artifacts.py` and fixtures, `docs/lifecycle/validate-internal-ideas.md`. | The package carries the binding; the check fails one without tag or commit; `pytest` is green. |
| 5.5 | **Choose the repository** (B2). (AI-1084) | `RV/SKILL.md`, `RV/references/record-writeback.md`, a new `RV/references/baseline-publish.md` linking to GovKit's setup rather than copying it. | The skill asks before writing; the reference lists the setup. |
| 5.6 | **Stale after an edit** (B8). (AI-1085) | `RV/scripts/check_validate_artifacts.py`, `tests/test_validate_artifacts.py` and fixtures, `RV/SKILL.md`. | A fixture edited after its commit is reported stale; `pytest` is green. |
| 5.7 | **Evals.** (AI-1086) Asks which repository; asks the person to tag and never tags; reads back before calling the package ready; a stale package is not ready; references copied, never invented. | `RV/evals/evals.json`, `FC/evals/evals.json`. | The dry run lists the new cases for both skills. |
| 5.8 | **Release.** (AI-1087) Minor bump to 1.18.0 and an *Updating to 1.18.0* section in `docs/rollout.md`. | `plugin.json`, `docs/rollout.md`. | CI is green. |

## Keeping this document current

- When the engine's ingest or commitment contract, or GovKit's pipeline, changes, update
  section 1 in the same pull request as the skill change that depends on it.
- Plugin files never cite this document or its identifiers.
