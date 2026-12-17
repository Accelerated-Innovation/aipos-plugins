# Feature Package Templates

> **Tool-agnostic.** These are the artifacts the rest of GovKit reads. The same content pastes into any tracker's fields — see `tracker-adapters.md` for the field mapping.

## Contents

- [The package](#the-package)
- [feature_source.md](#feature_sourcemd)
- [User stories](#user-stories)
- [Structured description](#structured-description)
- [nfrs.md](#nfrsmd)
- [Definition of Done](#definition-of-done)
- [Privacy impact](#privacy-impact)
- [eval_criteria.yaml](#eval_criteriayaml)

## The package

One directory per feature, named by its tracker key or a slug when there is no tracker:

```text
features/<key>/
  feature_source.md      # stories, description, DoD, privacy — always
  acceptance.feature     # tagged Gherkin — always
  nfrs.md                # measurable constraints — always
  eval_criteria.yaml     # GenAI mode only
```

These filenames are not arbitrary. `aipos-map-render`'s repo ingester and `aipos-feature-readiness`'s gate both look for exactly these names — writing them means the feature is readable by every downstream skill with no conversion step.

Stubs get the directory and a `feature_source.md` containing only the stub fields. The other files arrive in Feature mode.

## feature_source.md

Choose the mode-specific source block before filling the shared fields below.
**Opportunity and baseline mode** use references in place of the Outcome, Summary
and user-story sections; do not paste or quote the canonical outcome into them:

```markdown
## Source references
opportunity_ref: <exact supplied identifier>
decision_thread_ref: <exact supplied identifier, or unknown>
outcome_ref: <canonical source and section>

## Distinct local behavior
<Only if this feature has an observable effect not already expressed by the source
outcome; otherwise omit this section. Functional scope and Rules below still describe
the behavior needed for refinement.>
```

Use the remaining metadata, functional scope, exclusions, constraints and unresolved
register from the shared template. The Summary and user-story sections are for the
legacy epic/feature routes.

In an opportunity draft, the unresolved register (under **Open questions and gaps**, one
bullet per item) also holds incomplete scenario candidates with their Rule/source and
missing policy or parameter. Do not copy those
candidates into `acceptance.feature` as TBD scenarios. The supported scenarios can be
reviewed now without implying that the missing coverage has been supplied.

```markdown
# <Feature Name>

| | |
|---|---|
| **Key** | <tracker key, or `FEATURE-<folder>` when there is no tracker key> |
| **Source** | <system of record: jira / aha / markdown / none> |
| **Epic** | <epic name and link, or `—`> |
| **Release** | <release / slice> |
| **Type** | <feature type> |
| **Owner** | <owner> |
| **Primary persona** | <persona> |
| **GenAI** | yes / no |
| **Status** | Draft 0 — not yet refined |

## Primary user story

> **Legacy route only.** This section and the Secondary user stories below are written in epic
> and feature mode. In **opportunity** and **baseline** mode they are omitted entirely — the
> outcome reference and the Rules carry the scope, and a story would add a restatement to keep
> in sync with them. Omitting them is not an incomplete package; requiring them would
> reintroduce the prerequisite the opportunity route exists to remove.
>
> What replaces them: **outcome_ref** from Step O2, the **Rules** from O3,
> and the **opportunity reference**. Add a feature-local observable effect only when
> distinct from the source's outcome. Omit the Summary below if it would copy or
> paraphrase that outcome, investment rationale, strategic benefit or business case.


As a <primary persona>, I need <capability> so that <outcome>.

## Secondary user stories

- As a <persona>, I need <capability> so that <outcome>.

## Summary

<2–4 sentences in plain language. What becomes possible that wasn't before.>

## Functional scope

- <what this feature does>

## Out of scope

- <what it deliberately does not do, and where that lives instead>

## Dependencies

- <system, team, or feature this depends on, and what happens if it isn't ready>

## Produces

- <artifact-name — kebab-case name of an artifact this feature emits for others>

## Consumes

- <artifact-name — kebab-case name of an artifact this feature needs from another>

## Key user flows

1. <flow name> — <the path the user takes, in one line>

## Definition of Done

<checklist — see below>

## Privacy impact

<section — see below>

## Open questions and gaps

- **U1 · Blocking** — <anything unresolved, unmeasured, or assumed> Why: <what it could change>. Settled by: <person or evidence>.
- **U2 · Not blocking** — <…> Why: <…>. Settled by: <…>.
```

**List sections are bullets, and an empty list is a prose line.** `aipos-map-render` reads
Functional scope, Out of scope, Produces, Consumes, Definition of Done and Open questions and
gaps one bullet per item. So:

- Write the unresolved register as one bullet per item, never a table. Put Blocking / Why /
  Settled by inside the bullet, as above.
- When a list section is empty, keep the heading and write one non-bullet line under it:
  `No artifacts consumed.`, `Nothing unresolved.` Never `- (none)`, `- None`, `- n/a` or
  `- —`. A bullet is an item: in the 3 Dec dry run, `- (none)` under Consumes put an
  artifact called `none` on the map's chain. Keeping the heading shows the question was asked; omitting it reads
  as "not asked".

The **Status** line matters. Draft 0 is unreviewed by definition, and the header says so on the artifact itself, where it survives being pasted somewhere without context.

## User stories

```
As a <persona>, I need <capability> so that <outcome>.
```

The persona is a specific role, not "the user" where a real role is known. The capability is what they can do, not how the system does it. The outcome is why they care.

The most common defect is a restated capability in the `so that`:

| | |
|---|---|
| ✗ | …so that the claim is routed. |
| ✓ | …so that high-value claims reach a senior adjuster before the SLA clock runs out. |

If the `so that` can be deleted without losing information, it isn't an outcome yet.

Secondary stories exist for other personas or other outcomes of the same capability. Zero secondary stories is a valid, common answer — do not manufacture them for symmetry.

## Structured description

| Section | What belongs in it | Failure mode when skipped |
|---|---|---|
| **Summary** | Plain language, no jargon, 2–4 sentences | The feature means different things to different readers |
| **Functional scope** | What it does, as capabilities | Scope creeps because nothing said where it ends |
| **Out of scope** | What it deliberately doesn't do, and where that lives | The single largest source of rework |
| **Dependencies** | What must exist first, and the consequence if it doesn't | Discovered mid-sprint |
| **Produces / Consumes** | Named artifacts, kebab-case, from the Epic-mode scope boundaries | The feature map's dependency chain has no edges; sequencing risk stays invisible |
| **Key user flows** | The paths through the feature, one line each | Scenarios get written without a journey behind them |

**Produces / Consumes are structured, not prose.** One kebab-case artifact name per bullet (`context-pack`, `routing-decision`), matched string-for-string across features by `aipos-map-render` to draw its producer/consumer chain — `repo_ingest.py` parses these two sections directly. Spelling the same artifact two ways silently drops the edge, so reuse the exact names sibling features declared. The Dependencies section stays free prose for everything that isn't an artifact (teams, external systems, timing).

**Out of scope is not optional.** It is the section PMs skip most and the one that prevents the most rework. If the PM has nothing to put in it, prompt once from the adjacent features on the story map: what would someone reasonably assume this covers that it doesn't?

## nfrs.md

A markdown table, then the category headings, then the references block. The column names matter — this is the shape `aipos-map-render` and `aipos-feature-readiness` parse. The identifiers in the block are illustrations.

````markdown
# Non-Functional Requirements — <Feature Name>

| ID | Dimension | Requirement | Threshold | Evidence | Owner | Gap |
|---|---|---|---|---|---|---|
| N1 | Performance | Claim routing completes within the submission request | p95 < 400 ms | Load test in CI | Eng lead | |
| N2 | Security | Only adjusters in the assigned region can open a claim | 0 cross-region reads | Authz integration test | Security eng | |
| N3 | Compliance | Routing decisions are retained for audit | 7 years | Retention policy doc | Compliance analyst | Threshold unconfirmed |

## Performance
N1

## Security
N2

## Compliance
N3

```yaml
references:
  problems: [prob-7f3a9c2e41d05b88]
  decisions: [thread-2c81e0d94a7b6f13]
  evidence: ["zendesk:ticket:48213"]
```
````

**Owner is required** — the person or role who will produce the Evidence. Both gates score on it (`aipos-feature-refine` Step 7, `aipos-feature-readiness` dimension 7), and an unowned NFR is never measured. Where an NFR blocks release, say so in the Requirement wording.

Categories to walk — the **same ten areas the gates review**: **Performance · Security · Privacy · Reliability · Observability · Accessibility · Data quality · Compliance · Cost · Supportability**. Most features constrain three to five; walk all ten so a skipped area is a decision, not an oversight. Scalability concerns land under Performance or Reliability.

In GenAI mode, also walk: **Latency** (user-perceived, including model time) · **Token cost** (per request or per period) · **Model and vendor constraints** (which models are permitted, data residency, no-train guarantees) · **Observability** (what is logged about model behavior, and for how long) · **Evaluation cadence** (how often the eval set runs, and what a regression blocks).

### The category headings

The Product Definition Graph indexes a package's NFRs by `##` heading, one per category, and
reads six: **Performance · Security · Availability · Scalability · Observability · Compliance**.
The table is still the record; the headings are how the graph sees which categories the package
constrains.

- **One `## <Category>` heading for each of the six that has at least one applicable row** in the
  table (its Dimension is that word). A not-applicable entry gets no heading. Under it, the IDs of
  those rows, and nothing else: the requirement stays in the table, so there is one copy to edit.
- **Each heading once.** The graph refuses the whole package when a category heading repeats.
- **After the table, before the references block.** Repeat no table header under a heading: the
  gates read the first header row as the table's.
- **The other areas get no heading.** Privacy, Reliability, Accessibility, Data quality, Cost and
  Supportability stay in the table only; the graph does not index them yet.

### The references block

The fenced block after the table is how the Product Definition Graph connects the package to
what it came from when the package is indexed. Write it in opportunity mode, and in any mode where
the package came from a graph record. Leave it out when there is no graph record.

- **The fence opens with `` ```yaml `` and its first line is exactly `references:`.** Put no
  heading over it, and keep it after the table: the table is what the gates read, and the block is
  not an NFR.
- **Five keys, each optional:** `problems` (problem identifiers), `decisions` (decision-thread
  identifiers), `personas` (persona names as the graph holds them on that problem), `evidence`
  (source-evidence references), `findings` (study-finding references). Values are a list:
  `[a, b]`, or one `- item` per line. Quote a value that holds `#`, `:` followed by a space, or a
  comma.
- **Only identifiers the graph gave, copied exactly.** From the opportunity record, its evidence
  links and the evidence base's header. An evidence base number (`E3`), a filename or a transcript
  is not a graph identifier, so it never goes here.
- **An unknown identifier is left out, not guessed.** Leave out its key; if nothing is known, leave
  out the block. Name the missing link in the unresolved register. The graph records an identifier
  it does not hold as dangling and never creates it, so a guessed one is a broken link that looks
  real.

**An NFR without a threshold is a wish.** `aipos-feature-readiness` blocks on unmeasurable NFRs, so a missing number is going to surface either way. Write the requirement, leave `Threshold` empty, and name it in `Gap`. Never invent the number: a fabricated `p95 < 200 ms` becomes a commitment the moment someone reads this file without you in the room.

## Definition of Done

```markdown
## Definition of Done

- [ ] All acceptance criteria scenarios pass
- [ ] Automated tests written and passing in CI
- [ ] NFR thresholds verified with evidence
- [ ] Code reviewed and merged
- [ ] Security checks completed          <!-- if the feature touches authn/authz/sensitive data -->
- [ ] Performance checks completed       <!-- if the feature has a performance NFR -->
- [ ] GenAI evaluation thresholds met    <!-- GenAI mode -->
- [ ] Privacy mitigations implemented    <!-- if the feature processes personal data -->
- [ ] Documentation updated
```

Include the conditional lines only when they apply — a DoD full of permanently-inapplicable items trains people to skim it. Add team-specific items when the PM names them.

## Privacy impact

Ask directly: *does this feature process personal or sensitive data?*

If no, record the answer and move on:

```markdown
## Privacy impact

No personal or sensitive data is processed by this feature.
```

If yes:

```markdown
## Privacy impact

**Data processed:** <categories — name them; "user data" is not a category>
**Lawful basis / purpose:** <why this data, for this purpose>
**Retention:** <how long, and what happens after>
**Access:** <who can see it, and how that is enforced>
**Mitigations:**
- <minimization, masking, encryption, access control, audit logging — whichever apply>
**Residual risk:** <what remains, and who accepted it>
```

Then add `@nfr-privacy` scenario coverage to the Gherkin. A privacy claim with no scenario proving it is a paragraph, not a control — and a missing privacy path is a named blocker at the readiness gate.

Where a Data Protection Impact Assessment is required, say so and name it as a dependency. Do not attempt to write one here.

## eval_criteria.yaml

GenAI mode only. Three consumers read this one file, and a single shape satisfies all of them:

- `aipos-map-render`'s repo ingester reads the top-level `evaluation_criteria:` list; each item's `id`, `type`, `rule_link`, `method`, `pass_threshold`, and `gate` land on the feature card.
- `aipos-feature-readiness` checks the same list for thresholds, data, evidence, and owner.
- `aipos-metrics-emit` reads `mode` (must be `llm`, `deterministic`, or `none`), counts `llm_evaluation.criteria` when mode is `llm`, collects each criterion's optional `tool`, and reads `unit_tests.enforce_FIRST` and `code_quality.enforce_virtues` — two separate top-level blocks; it does not look for `enforce_virtues` under `unit_tests`. A file without a valid `mode` scores zero on the emitter's `eval_criteria` completeness component.

`llm_evaluation.criteria` is a YAML alias of `evaluation_criteria`, so the ingester's list and the emitter's mirror can never drift. Never write the mirror out by hand.

```yaml
mode: llm                 # llm | deterministic | none — the mode aipos-metrics-emit reports
multi_agent: false        # the PM's explicit answer to the agentic-behavior question — never inferred

evaluation_criteria: &criteria
  - id: E1
    type: groundedness
    rule_link: "Summaries reflect only the uploaded claim documents"
    method: "LLM-as-judge over the labelled eval set"
    tool: promptfoo
    data_source: "200-item labelled claim-summary eval set"
    pass_threshold: ">= 0.95"
    evidence: "Eval report attached to the PR"
    owner: "QA / evaluation owner"
    gate: blocking

  - id: E2
    type: latency
    rule_link: "Summary returns within the adjuster's review flow"
    method: "p95 over the eval set, measured end to end"
    data_source: "The same eval set, run against the staging endpoint"
    pass_threshold: "< 3s"
    evidence: "Latency report in CI artifacts"
    owner: "Eng lead"
    gate: blocking

  - id: E3
    type: safety
    rule_link: "No claimant PII appears in a summary shown to an external partner"
    method: "PII detector over eval set outputs"
    data_source: "Eval set outputs, full run"
    pass_threshold: "0 detections"
    evidence: "Detector report attached to the PR"
    owner: "QA / evaluation owner"
    gate: blocking

# Mirror for aipos-metrics-emit (mode: llm requires llm_evaluation.criteria >= 1).
llm_evaluation:
  criteria: *criteria

unit_tests:
  enforce_FIRST: true

code_quality:
  enforce_virtues: true
```

| Field | Meaning |
|---|---|
| `mode` | `llm`, `deterministic`, or `none` — how the feature's evaluation evidence is produced. GenAI features are `llm`. `aipos-metrics-emit` rejects any other value |
| `multi_agent` | `true` / `false`, from the PM's explicit yes/no answer to the agentic-behavior question. Omit the field entirely if unanswered — never guess. `aipos-feature-refine` requires it and will otherwise carry it as an open question |
| `id` | Stable identifier, referenced from `@evaluation` scenarios |
| `type` | What is being measured — groundedness, accuracy, latency, cost, safety, toxicity, refusal rate |
| `rule_link` | The business rule this evaluates, in the feature's own words |
| `method` | How it is measured, specifically enough that someone else could run it |
| `tool` | Optional — the evaluation tool that runs it (`promptfoo`, `ragas`, a named harness). `aipos-metrics-emit` aggregates these per package |
| `data_source` | The dataset, prompt set, or trace set that drives the evaluation |
| `pass_threshold` | The number, with its comparator |
| `evidence` | The artifact that lands in the PR or release review |
| `owner` | Who produces the evidence |
| `gate` | `blocking` or `advisory` — whether a failure stops the release |
| `llm_evaluation.criteria` | The alias `*criteria` and nothing else. `aipos-metrics-emit` counts this list when `mode: llm`; the alias keeps it identical to `evaluation_criteria` |
| `unit_tests.enforce_FIRST` | `true` — the package expects FIRST-principle unit tests. Read by `aipos-metrics-emit` as `enforce_first` |
| `code_quality.enforce_virtues` | `true` — the package expects the code virtues review. Read by `aipos-metrics-emit` as `enforce_virtues`. This lives in its own `code_quality` block, not under `unit_tests` |

`method`/`data_source`/`evidence`/`owner` are the fields both gates check (`aipos-feature-refine` Step 8; `aipos-feature-readiness` dimension 8 — "thresholds, data, evidence, and owner"). Filling them at authoring costs one question each; leaving them lands as a 0.5 at the gate.

Every criterion needs a supporting stated Rule or applicable inherited criterion.
The YAML example's policies, datasets, methods, thresholds, owners and gates are
illustrative, not defaults. When no quality policy exists, keep
`evaluation_criteria: &criteria []` (and its alias) empty and list the missing policy
in `feature_source.md`; do not populate it to improve a completeness score.

For a supported criterion, unknown `method`, `pass_threshold`, data or owner stays
`TBD` with the gap listed in `feature_source.md`. Such a draft is not ready; an
invented threshold is worse than a visible gap. Preserve a supplied measurable
quality Rule and its evaluation coverage even when unrelated fields remain unknown.

Keep this draft narrow. Full evaluation design belongs to refinement and to the team's eval tooling — this file's job is to make sure the feature arrives at refinement with the evaluation question already asked.

Non-GenAI features normally ship without this file. If the team tracks the metrics emitter's completeness score, a minimal `mode: deterministic` file — one `evaluation_criteria` entry pointing at the automated acceptance tests, no `llm_evaluation` block, and the two enforce blocks — is enough to score the component.
