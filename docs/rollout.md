# Install or replace the initial AIPOS plugins

The new package is `aipos@aipos`, containing all twenty-one `aipos-*` skills. The
repository and marketplace source are `Accelerated-Innovation/aipos-plugins`
(renamed from `govkit-plugins`; the old URL redirects).
Everything merged to `main` is released: the version in
`plugins/aipos/.claude-plugin/plugin.json` is the release, and each one is tagged
and listed on the [releases page](https://github.com/Accelerated-Innovation/aipos-plugins/releases).
The sections below say what an existing user must do when updating to a
version. The earlier [1.0.1 release record](release-check.md) is historical.

## Updating to 1.24.0

Adds `aipos-persona-create`, a twenty-first skill: describe a customer in plain words and get a
complete one-page persona back. Nothing existing changes.

- **Types**: user, buyer, customer and internal user, each with its own extra sections.
- **Marks**: every statement is evidence, inference or assumption. A description alone produces
  assumptions only.
- **Page**: an optional offline HTML page to edit, save as PDF, or download as Markdown. An edited
  line becomes an assumption, and an edited persona goes back to draft.
- **Not included**: saving personas to the Product Definition Graph. No write path exists.

## Updating to 1.23.0

A new skill, `aipos-ai-assurance`, checks an AI product against its risk tier before the
validation gate (AI-989). Before, nothing carried the risk tier into Validate, the eval stub was
never turned into anything that runs, and nothing checked the product against what its tier
requires.

- **The tier comes from intake**: the skill reads the outcome of the company's use case intake
  (risk Low, Medium or High, materiality, evidence required, specialists, reasons). It never works
  out a tier. A missing or held outcome, or a product that now decides, does or accesses more than
  intake assessed, leaves the check not met.
- **Evaluation draft**: the eval stub becomes a GovKit evaluation (version 2) draft. The stub sets
  the numbers and the tier decides what blocks: red team and fairness from Medium, human-in-the-loop
  and expert evaluation at High. A missing target is an open question. The skill never runs it.
- **Red-team set**: 10 to 20 pass/fail inputs aimed at the exposure areas the intake rated high.
- **Conformance check**: met only with a standing tier, every blocking criterion passing, and a
  sign-off from every specialist the intake names (plus Legal & Compliance at High), each recorded
  with who, role, date and who stated it.
- **Paths and check**: `validation/<opportunity>/eval_criteria.yaml` and `conformance.md`. When
  `conformance.md` is present, `check_validate_artifacts.py` checks its sections, its status and its
  sign-offs.
- **Rapid-validation**: the eval stub hands off to the new skill, and the viability brief cites the
  conformance check in its output quality summary.

**Migration.** None. Folders without a conformance check are checked as before. Product-vision's
review tiers are unchanged; they decide who reviews a vision, not the product's risk tier.

## Updating to 1.22.0

`aipos-epic-create` now coaches the problem statement as a conversation. Before, its replies
were long and often asked several questions at once.

- **One question at a time**: each reply plays back what the PM said in a sentence or two, then
  asks one question, normally in under 100 words. Gaps and side notes are held until the final
  statement.
- **Root cause first**: "we don't have enough people" is treated as a clue, not a cause. The
  skill asks what is driving the demand or what changed, and how the PM knows. A cause nobody
  has checked is recorded as an assumption to validate.
- **Final check**: the finished statement is shown with four checks (a problem rather than a
  solution, a named role, a measured or marked consequence, benefits that are outcomes) and
  waits for the PM to confirm it. A sound statement the PM brings goes straight to this check.
- **A PM who holds firm**: after two pushes the skill keeps the PM's wording, marks the
  statement provisional and adds it to Open Questions.
- **Title**: with no title supplied, the skill makes up a placeholder and asks the PM to refine
  it once the problem statement is confirmed.

Known limits, from the model-graded evals:

- It does not always say that a draft's problem claim lacks evidence.
- It does not always offer that a rough estimate is fine when asking for success metrics.
- It can spend extra questions on the cause before reaching the final statement.
- It can state a likely cause as fact before the PM has confirmed it. Correct it when it does.

**Migration.** None. The epic template and its field names are unchanged.

## Updating to 1.21.0

`aipos-rapid-validation` can now draft the agreement for a pilot with design partners (AI-987).
Before, the pilot stage had no artifact and its terms lived in notes.

- **Pilot agreement**: artifact 8, under "Will the solution actually solve it?", in a new
  `references/pilot-agreement.md`. Every success criterion names what it settles (an unverified
  claim or contradiction in the evidence base), a measure, a strong and a weak threshold and the
  action at each, set before the pilot starts.
- **Draft, not agreed**: the skill writes Draft for agreement and changes it for a partner only
  when the person says that partner agreed. It writes no legal clauses or signature block, marks
  the data and exit terms for Legal & Compliance, and leaves any term nobody supplied (price,
  retention, liability) open.
- **Mandate and origin**: a pilot longer than the horizon or budget is reported on the mandate
  cost line, never refused. A Solution Framing canvas that recommends the pilot is cited as its
  origin, never as a GO.
- **Path and check**: saved at `validation/<opportunity>/pilot-agreement.md`, with a writeback
  to-do. When present, `check_validate_artifacts.py` requires its sections and a tied, complete
  row for every success criterion. The evidence base's "Validation work completed" table has a
  Pilot row.

Running the pilot and reviewing it with the partners are not covered yet.

**Migration.** None. The pilot agreement is optional; folders without one are checked as before.

## Updating to 1.20.0

`aipos-rapid-validation` can now record the decision at the validation gate in the Product
Definition Graph (AI-985). Before, a GO was a line in the viability brief and nothing recorded it.

- **Recording a GO**: a new `references/commitment-record.md`. The skill writes the contract the
  approval binds, `commitments/<opportunity>/contract.json`, from the commitment package in
  GovKit's behavior-contract format, and calls `approve_commitment` with `dry_run` first. It
  shows the record as it would be stored and writes only on the person's explicit yes to that
  preview, with the same idempotency key. The approver is whoever is signed in: no identity is
  ever passed, and the skill checks no role. Each refusal is explained and nothing is claimed.
- **Read back**: after a write the skill reads `get_commitment` and reports, for each repository,
  whether the commitment authorizes work. It never calls an approval ready to build on its own.
  The engine's id is saved to `commitments/<opportunity>/commitment.json`, with the contract.
- **Replace and withdraw**: moving to a newer baseline is `replace_commitment`, with a contract
  of its own under `commitments/<opportunity>-<n>/`; withdrawing is `invalidate_commitment`.
  Both are previewed and need the same yes.
- **NO-GO and REVISE**: the graph cannot record them yet. The viability brief names the failed
  assumption, or what must change and where the work goes back to, and says the decision is not
  recorded in the graph.
- **The three states**: the skill still never decides an approval. It can carry the accountable
  person's decision, in their own session, after they have seen what will be recorded.

**What it needs.** The engine's commitment tools are switched off until these evals pass, so
until the engine's owner turns them on the skill says the decision cannot be recorded. The
contract's digests come from GovKit; until GovKit can produce them from the command line, the
skill says the contract is not sealed and does not approve.

**Migration.** None. Commitment packages from 1.18 and 1.19 are what the contract is written from. A GO
recorded some other way before 1.20 has no `commitment.json`; add one with the id the engine
assigned.

## Updating to 1.19.0

Feature creation, refinement and readiness can use the [version 2 evaluation handoff](../plugins/aipos/references/evaluation-v2/README.md) with compatible backend and CLI consumers. Install the validator dependencies before offline review. The map and metrics also accept older packages. No installed package is converted automatically.

## Updating to 1.18.0

A feature package selected at the validation gate is now published to the Product Definition
Graph as a baseline, and the commitment package binds that baseline (AI-984). Before, the package
named a commit and the graph had no way to know which feature packages the decision was about.

`aipos-feature-create` changes how `nfrs.md` is written:

- **Category headings**: after the NFR table, one `## <Category>` heading for each of the graph's
  six categories (Performance, Security, Availability, Scalability, Observability, Compliance)
  that has a row, each once, listing only row IDs. The table stays the record; existing readers
  of it are unchanged. A repeated category heading makes the graph refuse the package.
- **References block**: a fenced `yaml` block at the end whose first line is `references:`,
  listing the problems, decisions, personas, evidence and findings the package came from, copied
  exactly from the graph. Unknown identifiers are left out and listed in the unresolved register.

`aipos-rapid-validation` changes in four places:

- **Which repository**: the skill asks once, before the first write, where the Validate documents
  and feature packages go. The default is the repository that will build the product when it has
  GovKit; a spec repository named after the opportunity is the alternative. A new
  `references/baseline-publish.md` lists the one-time setup (GovKit's `baseline.yml` pipeline,
  registering the repository, the pipeline settings, protecting `baseline/*` tags) and what each
  publish failure means.
- **The person tags**: once the selected packages are merged on main, the person tags the commit
  `baseline/<opportunity>/<n>` and pushes it; the pipeline publishes it. The skill never creates,
  moves or pushes a tag and never asks the graph to index one.
- **Commitment package**: the bindings gain **Repository**, **Baseline tag** and **Indexed**
  lines; the source key line is gone. Selected behavior uses the graph's identifiers,
  `<package>#rule:<slug>` and `<package>#scenario:<slug>`, with `<package>` the folder under
  `features/`. **Indexed** is yes only after the tag's commit and every selected scenario were read
  back from the graph; otherwise the package is not ready for commitment.
- **Stale after an edit**: a selected package whose `acceptance.feature` changed after the bound
  commit makes the package not ready until the next tag is published and bound.

The format check gains `repository-name`, `baseline-tag-name` and `not-indexed`, and
`missing-binding` covers the new lines. When the Validate folder is in a checkout of its
repository, it also reports `stale-baseline` and `revision-not-found`.

**Migration.** A commitment package written by 1.17 has no Repository, Baseline tag or Indexed
line, and names behavior as `<source>/FEATURE-<key>#rule:<slug>`, so the check reports
`missing-binding` and `unqualified-reference` on it. Add the three lines (`unknown` or
`not confirmed` while the package says it is not ready), remove the source key line, and rewrite
each reference as `<package>#rule:<slug>`. Feature packages drafted before 1.18 have no category
headings or references block; the graph still ingests them, without their NFR categories or
links, until they are added. Repositories that will publish need the setup in
`references/baseline-publish.md`.

**The commitment file is `contract.json`** (AI-1073). GovKit renamed
`commitments/<key>/baseline.json` to `commitments/<key>/contract.json`, and `govkit
verify-contract` fails a package that holds only the old name. `aipos-feature-create` now names
`contract.json` as the approved commitment it materializes from. Rename the file in each
commitment package; its content and digest do not change.

## Updating to 1.17.0

An idea that started inside the team can now enter the Validate phase and be committed (AI-962).
The decision at the validation gate is recorded against a problem, its decision thread and an
opportunity reference. Before, an internal idea that never came through signal intake and
clustering had none of them.

`aipos-rapid-validation` changes in three places:

- **Entry route** (new, `references/internal-idea-entry.md`): for an idea the Product Definition
  Graph does not hold, the skill runs the similarity check first (attaching to a strong match,
  re-proposing an archived one, and reporting an unavailable index as a check that did not run,
  never as no duplicates), previews the proposal with a dry run, and proposes only after the
  person's yes. It returns the problem and thread identifiers exactly. **Proposing never approves
  the idea or starts an exploration**: that stays the discovery lead's separate decision. With no
  engine connected, it prepares the five Intent fields and says nothing was recorded.
- **Intake**: a fourth path for such an idea, and the problem, decision thread and opportunity
  ref are collected when the study is planned and written into the evidence base header. For a
  proposed problem, which has no opportunity identifier yet, the opportunity ref is its problem
  identifier.
- **Commitment package**: the single "Opportunity / decision thread" line becomes three lines,
  **Problem**, **Decision thread** and **Opportunity ref**, copied from the evidence base. Any of
  them unknown means not ready for commitment.

The format check gains two rules: `missing-binding` (one of the three lines is absent, or unknown
while the package does not say it is not ready) and `binding-mismatch` (a value differs from the
evidence base's).

**Migration.** An existing `validation/<opportunity>/` folder written by 1.16 has the old single
line, so the check now reports `missing-binding` on its commitment package. Replace the line with
the three lines in both the evidence base header and the package, copying each identifier
exactly, or writing `unknown` where nobody has one yet.

Recording the commitment through the engine comes separately, with aipos-plugins issue #116.
Ranking a proposed problem once its first evidence arrives is an engine change, tracked in the
engine's issue tracker.

## Updating to 1.16.1

`aipos-rapid-validation`'s format check no longer fails a document that names a calendar
quarter (AI-961). "Q4 planning session", "the Q3 roadmap", "due Q1 2027" and "a Q2-review item"
read as quarters, not as citations of an open question in the commitment package. Only Q1 to Q4
followed by a year or a planning word count as quarters; "Q4 blocks commitment" or "Q5 planning"
is still checked as a citation.

`aipos-map-render` has two fixes. An evals file with `evaluation_criteria: []` now means no
criteria: before, the ingester fell through to the whole file and showed its other top-level
keys as criteria, so re-ingesting such a package removes them from the map. And
`repo_ingest.py` and `render_map.py` now read and write their JSON files as UTF-8 rather than the
system codepage, so a package with a character the Windows codepage cannot encode, such as
`≥` in a threshold, ingests and renders there.

No document format changed; no migration.

## Updating to 1.16.0

Each section of the Validate phase's outputs now has one home (AI-961). Before, the viability
brief carried the evidence ledger, a gap log that repeated the package's open questions, and the
whole commitment package under its GO handoff, so the same content was often written twice.

`aipos-rapid-validation` now writes three separate documents, and `aipos-feature-create` has the
format of a fourth:

- **Evidence base** (new, `references/evidence-base.md`): the running record of an opportunity's
  validation: the mandate ledger, the validation work completed, and numbered findings (`E1`),
  contradictions (`C1`) and unverified claims (`U1`). Study artifacts keep their five-line
  header as a snapshot.
- **Viability brief**: the recommendation only. It points to the evidence base, cites findings by
  `E` number, numbers its gaps and risks `R1`, and on GO points to the commitment package.
  **Behavior change:** the brief no longer contains a "Validation work completed" table, the
  commitment package, or "Supporting inputs".
- **Commitment package** (`references/commitment-package.md`): its own document, with a numbered
  unresolved register (`Q1`). Its rules are unchanged: qualified references, a full SHA,
  *prepared* only, blocking versus not blocking.
- **Development handoff** (`aipos-feature-create/references/development-handoff.md`): the
  format of the document Development starts from after a recorded GO. No step writes it yet.

In a spec repo the four documents live at fixed paths, `validation/<opportunity>/evidence-base.md`,
`viability-brief.md`, `commitment-package.md` and `development-handoff.md`, beside `features/`.
`scripts/check_validate_artifacts.py validation/<opportunity>/` checks their structure:
each document at its path with its sections, no section copied into another, qualified
references, a full SHA, and every cited number defined where it belongs. The skill runs it
after writing there. `docs/lifecycle/validate-artifacts.md` records the review behind this.

Existing briefs and packages stay readable and nothing is migrated automatically. A folder
written before 1.16.0 fails the check until its brief is split as above; re-run the viability
brief to produce the new layout. Tracker attachment names are unchanged.

## Updating to 1.15.0

The Validate skills speak the lifecycle's new structure (AI-960). `docs/lifecycle/validate.md`
catalogs the Validate phase: its four stages (plan and prototype, test, pilot, and define the
scope and commit) and the activities in each. `aipos-rapid-validation`, `aipos-feature-create`,
`aipos-feature-refine` and `aipos-feature-slice` now name the Validate phase, the validation
gate and Development where they said "Pillar 2" and "Pillar 3", and each says in plain words
which activity it serves. Drafting the behavior starts from the opportunity, and refinement
folds in the validation findings.

`tests/test_validate_skill_vocabulary.py` keeps the four skills free of pillar names, old step
numbers and maintainer outline IDs.

No output shape changed: the feature package, the batch JSON that `aipos-map-render` reads,
`change_package.py`, `compute_size.py`, the tags and the Development Token are as in 1.14.2.
Existing users need no migration.

## Updating to 1.14.2

`aipos-feature-create` output now reaches the map intact (AI-959). The unresolved register under
**Open questions and gaps** is written one bullet per item, never a table, and an empty list
section keeps its heading with a prose line (`No artifacts consumed.`) instead of a `- (none)`
bullet. The opportunity-mode description now leads with "draft the behavior from an
opportunity"; epic decomposition is named as the legacy route.

`aipos-map-render`'s `repo_ingest.py` also accepts packages written the old way: a table under a
list heading is one item per body row, and placeholder items (`none`, `(none)`, `n/a`, `—`) are
dropped. **Behavior change:** this applies to all six list sections (scope, out of scope, open
questions, definition of done, produces, consumes). Re-ingesting an existing corpus can raise a
card's open-question count (registers that were tables), add items to any list section that was
written as a table, remove an artifact called `none` from the chain, and empty a list whose only
item was a placeholder (`- (none)` under Out of scope is now `[]`, not `["(none)"]`). Prose
fields and keys are unchanged.

## Updating to 1.14.1

Feature keys agree between `aipos-feature-create`, `aipos-workflow-create` and
`aipos-map-render` (AI-958): a package with no tracker key is `FEATURE-<folder>`, per the new
"Feature keys" section of `references/spec-identifiers.md`. feature-create writes that key in
the **Key** row instead of `—`; workflow-create copies keys from `features.json`, not folder
names; `workflow_resolve.py` adds a `suggestion` to a `dangling-ref` that used a folder name.

**Behavior change:** `repo_ingest.py --epic` is deprecated and ignored, with a warning; it used
to replace the `FEATURE` prefix. If you passed it, re-ingest and repoint references written with
the epic prefix. All other keys are unchanged.

## Updating to 1.14.0

`aipos-opportunity-package` gains a governed release for runtimes that host it in-process
(discovery-engine feature 31, ADR-AIG-044; requested in #106). Additive only: the procedure in
`SKILL.md` is unchanged, the seven eval cases are unchanged, and a client that ignores the new
`soaa/` folder behaves exactly as before. What is new in the skill folder:

- `soaa/manifest.yaml`, the SOAA governance contract: identity and provenance; applicability;
  the procedure, references and examples; success, failure, stop and escalation conditions;
  inputs, outputs, artifacts and errors; dependencies; authority, with each of the seven MCP
  reads mapped to a capability (`get_problem` → `pdg.problem.read`, and so on) and the writes
  it never calls (`propose_problem`, `attach_intent`, `find_similar_problems`, …) prohibited;
  and its evaluation obligations. It declares what the skill needs and grants nothing.
- Four flat string keys under `metadata` in the `SKILL.md` frontmatter: `soaa-profile`,
  `soaa-manifest`, `soaa-manifest-digest` and `soaa-release-id`.

The skill's first release is `skill-opportunity-package-v1.0.0`, tagged on the merge commit of
this version. Its package digest, computed in the skill folder as
`find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum | sha256sum`, is:

```
9c362290fe244d59acd9bfc99f3b1288856add09f1a369b77d261ae7b9a0526f
```

`tests/test_skill_release_contract.py` holds the contract: the four keys agree with the
manifest, every read is mapped, the writes are prohibited, and the folder holds no symlink,
script, executable bit or `#!`. Existing users need no migration.

## Updating to 1.13.1

Routing fix: `aipos-map-render` and `aipos-workflow-create` now say which goes first when a journey
diagram is requested for a journey with no `workflow.json` — workflow-create authors the source and
hands rendering to map-render. `aipos-map-render` also says that a scored map of unreviewed draft packages means draft-quality scores from feature-refine, and that complexity scoring comes from feature-slice only when asked for. Skill descriptions only: routing selection changes; no executable behavior (scripts) or file-format change.

## Updating to 1.13.0

Adds `aipos-problem-clustering`, a nineteenth skill, for step 2 cluster review: compare
candidate problems on their evidence; suggest merges and splits that cite the references for
every side; show quotes only as redacted excerpts (at most five); and prepare accepted
corrections as **pending** hand-offs. It never applies a correction — and the engine currently
has no merge/split correction path, so a prepared correction's destination is TBD.

It bundles `scripts/overlap_signals.py` (shared evidence, origins and personas as signals, not
verdicts) and `scripts/render_board.py`, which renders the **Cluster Review board**: an offline
HTML file opened in a browser, not an in-chat panel. The shared rules for any such view live in
the new `references/panel-contract.md`. No migration is needed.

## Updating to 1.12.0

Adds `aipos-signal-intake`, an eighteenth skill, for step 1 coverage: every step 1 signal source
(Gong, Zendesk, Jira/ADO tickets, CRM notes, product usage, eval drift) in one table with
connection state, records present in the graph, last ingestion and volume in the window — each
from its own basis, each `unknown` without one — and a drafted connector request for each
missing source. It is read-only and never starts an ingestion run. Freshness stays **unknown**
until the engine exposes an ingestion-status read; this release reports records present in the
graph and supplied inventories, not authoritative freshness. No migration is needed.

## Updating to 1.11.0

Adds `aipos-agent-contract`, a seventeenth skill, for step 7: one contract per agent — inputs,
tools with their side effects (read, write, external send) and human-confirmation status,
outputs, guardrails, escalation triggers with the human role each goes to, and human
checkpoints. Anything not decided is a TBD with an owner, never invented. The schema lives once
in `references/agent-contract.md`; the skill bundles a standard-library completeness checker.
`aipos-feature-create` now derives agent eval coverage from a contract when one exists, and
`aipos-workflow-create` points agent actors to their contract. No migration is needed.

## Updating to 1.10.0

Adds `aipos-opportunity-package`, a sixteenth skill, for step 4 → gate 1: packaging a graph
problem into the four-part Structured Opportunity (evidence, hypothesis, impact estimate,
recommended action) a reviewer can accept or reject without reading the raw signals. It is
read-only over MCP, cites every evidence line to a graph reference, and marks user-supplied
and unknown inputs in the impact estimate rather than defaulting them.

The impact estimate writes out its formula, applies a rate to the population it was measured
on, keeps the modeled baseline cost apart from achievable savings (savings need an explicit
`[A]` reduction assumption), and leaves a range **TBD** when the evidence cannot bound it.
Packages built from supplied records open with their source mode and never call those
records live or verified.

Proposing and attaching are not part of this release: the skill does not call
`propose_problem`, `attach_intent` or `find_similar_problems` even where a server advertises
them, and never simulates a write. Existing skills need no migration.

## Updating to 1.9.1

Corrects the portfolio prototype before its first release: connected captures have an accurate
source label, outcome answers preserve target operators and the direction of change, and
malformed account/resource containers fail with a clear load error. Renderer, capture and
asset packaging use UTF-8 explicitly across platforms. The catalog and evaluation fixtures now
match the implemented behavior. No changes to the engine API or snapshot contract are required.

The unreleased 1.9.0 work below is included in 1.9.1; existing released skills need no migration.

## Updating to 1.9.0

Adds `aipos-portfolio-dashboard`, a fifteenth skill, for inspecting the synthetic Harborlight
portfolio in chat and rendering a portable offline HTML dashboard. It includes product,
lifecycle and disposition filters, 32 case details, evidence, commitment history, measured
outcomes and ten guided deterministic questions. Research allocation and repository map
rendering retain their existing owners.

The skill accepts its complete bundled `demo-portfolio.v0.2` fixture or captures the existing
discovery-engine portfolio read tools over streamable HTTP MCP. Capture exhausts the catalog
and all case details at one graph revision. The HTML identifies its actual transport, capture
time and graph revision; rerun capture to refresh it. This is a fixed snapshot with guided
queries, not a live or general AI chat interface.

- The renderer requires only Python 3.11+. MCP capture additionally requires the packages in
  the skill's `scripts/requirements.txt`; explicit `--transport rest` remains available.
- MCP capture is the default and never falls back to REST after an error. Configure the chat
  host for the engine endpoint and allow its three portfolio read tools. The engine's local
  `auth-headers` helper supplies temporary credentials. Already-running chats may need a
  host restart to discover newly configured tools.
- Captures preserve the graph digest and add a separate snapshot checksum. Partial or mixed
  revisions are refused. Optional narrative bodies are verified against graph resource
  digests; missing narratives and account display names remain unavailable.
- No API token is embedded in HTML and the consumer performs no graph writes. The MCP server
  remains in discovery-engine; this skill supplies a client and renderer.

This release combines the previously unpublished 1.6–1.8 local prototype increments. Existing
released skills require no migration. The live local graph path requires discovery-engine
feature 25; the bundled fixture works without it.

## Updating to 1.5.2

`verify_vision.py --todo` told the author there was nothing to do while their own record was not ready.

- **An open blocking raise is now a question to close.** `R8` sat on the list of checks excluded as
  "the author cannot close this". Waiting on a reviewer to respond is not the author's to close;
  dispositioning the raise that reviewer left is exactly their job. `R7` stays excluded.
- **Advisory checks reached no list at all.** The todo loop only considered blocking checks, so an
  unanswered advisory raise could sit open indefinitely with nothing anywhere saying so. Failing
  advisory checks now appear under the owner's call.
- **`R8` and `R14` carry actions**, so the list reads as instructions rather than status.

Found while dispositioning raises on the first vision run through the released skill. Rules 2.1.1.

## Updating to 1.5.1

Fourteen defects found by review on the `aipos-product-vision` PR, before it shipped. Four let a
control fail silently open, and the readiness rules now say what the verifier does rather than what
it was meant to do.

- **Learn mode.** A grant block with nothing in it (`learn_mode: {}`) selected Commit mode, bypassing
  every Learn check including the one that would have reported the empty grant. It is now Learn mode
  and fails L1. A grant must also carry `triage_at_grant`, or a risk trigger that goes live after the
  grant produces no promotion signal.
- **Blocking checks that passed on no answer.** `B0: {}` satisfied V13. An unowned sizing gap
  satisfied V4. A linked but unaccepted opportunity satisfied R2. A revision with no predecessor was
  read as a new vision — now R18.
- **Governance gates.** Ratification must name the accountable owner, not just somebody (R16). A
  review counts as a response only with a named responder, a real date and a routed reviewer (R7).
  A blocking raise closes only on a documented disposition type carrying that type's fields (R8).
  `review_by` must parse as a date (L2).
- **Facilitation.** `questions.py` now prints required follow-ups and choice lists, so A4's reason,
  A7's how and basis, and D3's stop-ask-or-hand-off are asked rather than skipped. The
  product-language warning uses word boundaries — it was firing on "storage", "rapid" and "capital".
- **References.** `vision-schema.md` documented v1 block shapes (`A4` as the claims list, `F1i` as
  the statement check); a record written to it failed V3 and V12. It now matches the verifier.

Existing records are unaffected: every shipped fixture already satisfied the stricter rules. Rules
version 2.1.0.

## Updating to 1.5.0

A fourteenth skill, `aipos-product-vision`, writes the PMLC Step 6 Product Vision and takes it
through review and ratification.

- **New skill.** Ask for a product vision, or for Step 6, and it drafts the artifact, routes the
  reviewers and computes readiness. Nothing else changes behaviour; no existing artifact, file
  layout or script is touched.
- **`aipos-product-strategy` no longer answers to "product vision".** Its description said it
  covered one, meaning the vision statement inside a Product Opportunity Brief. Both descriptions
  now draw the line: the brief holds the strategic choices, and the vision is the Step 6 artifact
  with its own review and ratification. A request for a brief still routes to product-strategy, and
  its behaviour is unchanged. If your team says "product vision" and means the brief, say "brief".
- **Two things are computed, and one of them is owned elsewhere.**
  `data/engagement-policy.json` decides which reviewers a risk tier engages, and Security and
  Compliance own it. It ships at `2.0.0-pilot` and is marked `maturity: pilot` - it has been run
  against one real vision, not hardened for client use. Review it before this skill is used on
  client work.
- **Learn mode.** The same artifact at exploration depth, granted by the accountable owner after
  triage rather than chosen at setup. Ratifying any vision records agreement on direction, not
  approval to build.

Nothing to do beyond updating.

## Updating to 1.4.1

The canvas verifier's two study-finding rules now read the graph, not a system name.

- **Transcription.** A `[T]` figure citing a `study_finding` row is refused
  whichever system recorded the finding. Records of a system that records findings
  into the graph are refused too; ReOps is the only such system, named once in the
  verifier (`FINDING_SYSTEMS`). The code stays `T_FROM_REOPS`, so nothing matching
  on it breaks.
- **Source breadth.** Findings of one study count as one source when a
  `study_finding` row in the read carries the lineage entry — no longer because the
  entry starts with `reops:`.

Nothing to do beyond updating. With today's engine, which records findings only from
ReOps, a canvas's errors are unchanged; at most, the source-breadth count and the
`SINGLE_SOURCE` warning can differ for a `reops:` lineage entry that is not a finding
in the read.

## Updating to 1.4.0

A study finding in the Product Definition Graph can now be a canvas baseline. A
finding is a researcher's measured result — metric, value, unit, sample size and
method — recorded in ReOps and held by the graph; the engine returns it as
`measurement` on the finding's `list_evidence` row (engine feature 18).

- **A finding that is the metric is the baseline.** Cite it `[E]` with its own
  value, and the baseline is graph-backed, so Proceed can be recommended. The
  verifier checks the number (`FINDING_MISMATCH`) and, where the canvas unit is
  recognisable, the unit (`FINDING_UNIT_MISMATCH`); the PM confirms it is the
  same measure. A finding that measures a related rate is a candidate: once the PM
  confirms it, the derived figure is `[I]`, citing the finding.
- **No transcription from ReOps.** A `[T]` figure citing a `reops:` record is
  refused (`T_FROM_REOPS`): a ReOps figure reaches the canvas as a finding in the
  graph. The missing-baseline to-do now asks for the finding to be recorded in
  ReOps. `[T]` still works for other sources.
- A finding the graph returns with `measurement: null` backs no number
  (`FINDING_UNREADABLE`).

**If you have saved canvases:** re-run the verifier on any canvas with a `[T]`
figure citing a `reops:` reference. It now fails with `T_FROM_REOPS`; make that
field an evidence GAP with a "record the finding in ReOps" to-do. Canvases without
`[T]` on ReOps records need nothing.

## Updating to 1.3.3

The Solution Framing canvas and the viability brief now say plainly that they make
different decisions. A canvas's Proceed / Pivot / Park is a learning decision made
before any experiment — run its validation plan, rework the approach, or defer.
The viability brief's GO / REVISE / NO-GO decides production investment once the
evidence is in. They no longer map onto each other: a canvas Proceed is cited as
where validation started, never carried into a brief as GO. Approval authority is
unchanged. Rendered canvases add a line saying the recommendation is about the
validation plan.

Also in 1.3.3, for `aipos-solution-framing`: a workshop goes straight into panel 1
at workshop pace (1.3.2's one-question rule now clearly covers set-up only), a
figure is offered for transcription only when its record has a link to read from,
and a volunteered figure is recorded beside its GAP before moving on to the target.
Nothing to do beyond updating; no files move.

## Updating to 1.3.2

`aipos-solution-framing` asks one question per turn while setting up, states the
mode instead of asking for it, and checks a hand-made canvas properly: it
recomputes drawn figures, proposes a candidate baseline the canvas already holds,
and offers a graph-backed rebuild. Nothing to do beyond updating; no files move.

## Updating to 1.3.1

1.3.1 delivers `aipos-map-render` guidance that shipped after 1.3.0 without a
version bump, so installations updated to 1.3.0 before 2026-09-25 do not have it:
journey answers are given only after a render, a scenario under a referenced
Rule is placed through `aipos-workflow-create`, and readers are told how to get
both answers from the page. Nothing to do beyond updating; no files move.

## Product strategy (since 1.2.0)

`aipos-product-strategy` shipped in 1.2.0. Canvas decision language, graph
baseline access, and first-evidence intake are tracked follow-ups, not
prerequisites for using the brief workflow. Existing downstream evidence and
approval rules continue to apply. Its [verification record](plans/2026-09-24-aipos-product-strategy.md)
lists what was checked at release; full Anthropic model evaluations, native
installation, and connected-workflow checks were not run then.

## Updating to 1.3.0

1.3.0 renames four skills and adds interactive journey diagrams. Update as in
[Later updates](#later-updates), then start a new session.

| Before 1.3.0 | From 1.3.0 |
|---|---|
| `aipos-workflow-map` | `aipos-workflow-create` |
| `aipos-feature-map` | `aipos-map-render` |
| `aipos-quarterly-planning` | `aipos-exploration-planning` |
| `aipos-solution-design` | `aipos-solution-framing` |

There are no aliases. Anything that names an old skill — saved prompts, team
docs, hooks, scripts calling `skills/aipos-feature-map/scripts/...` — needs the
new name.

**Solution canvases move folders.** The canvas is now the *Solution Framing*
canvas, saved under `solution-framing/<slug>/` rather than `solution-design/<slug>/`.
To resume an existing canvas, move its folder first:

```bash
git mv solution-design solution-framing   # or plain mv if the folder is not tracked
```

Renders from 1.3.0 on say "Solution Framing" in the canvas header.

**Journey diagrams.** `aipos-map-render` draws L1 / L2 / L3 journey diagrams
from one or more workflows (`render_map.py -w` repeats), showing which scenarios
specify a journey and which journeys a feature change affects. The viewer ships
prebuilt; nothing extra to install. Maps rendered before 1.3.0 are unchanged
until re-rendered.

## New installation

```bash
claude plugin marketplace add Accelerated-Innovation/aipos-plugins
claude plugin install aipos@aipos
claude plugin list
claude plugin details aipos@aipos
```

Start a new session so it loads the updated catalog.

## Replace an early installation

Inspect `claude plugin list --json` to see which old plugins are installed and
at which scope. Uninstall only those present, using their original scope. For
user-scope installations:

```bash
claude plugin uninstall aipos-p1@aipos --scope user
claude plugin uninstall aipos-p2@aipos --scope user
claude plugin uninstall govkit@aipos --scope user
claude plugin marketplace update aipos
claude plugin install aipos@aipos --scope user
claude plugin list --json
claude plugin details aipos@aipos
```

Use `--scope project` or `--scope local` from the corresponding project when
that is where an old plugin was installed. Remove old entries at every scope in
which they remain enabled; do not retain old and new packages together.

Check that only `aipos@aipos` is enabled for this marketplace and its inventory
contains thirteen skills. Start a new session. Existing `.govkit/` artifacts and
feature packages need no conversion. There are no compatibility aliases or
migration scripts.

## Later updates

Refresh the marketplace and update the installed plugin at its installed scope:

```bash
claude plugin marketplace update aipos
claude plugin update aipos@aipos --scope user
```

Maintainers: every change under `plugins/` bumps the version in `plugin.json`,
which is what makes it reach installed users; see
[Releases](../CONTRIBUTING.md#releases). Historical plans and evaluation traces retain
the identities recorded when they were created.
