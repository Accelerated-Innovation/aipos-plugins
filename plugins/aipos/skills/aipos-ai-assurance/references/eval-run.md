# 2 — Draft the evaluation, and read back the results

**Produces:** an evaluation draft in GovKit's format (version 2) whose blocking criteria follow the
risk tier, and later, a reading of the results against it.

The eval stub, from `aipos-rapid-validation`, says what good means and sets the numbers. The risk
tier says how much of it must pass before the gate. This reference joins the two. It never changes
the stub's numbers and never runs anything.

## Before you start

You need:

- **A usable risk tier**, from `risk-tier.md`. Without one, stop: the check is not met.
- **The eval stub**: its quality dimensions with their bars, its safety cases, its starter set,
  and its threshold for the Validation Decision. Without one, send the person to
  `aipos-rapid-validation` to write it first.

## What the tier makes blocking

The tier decides **which** criteria block. The stub decides **the numbers**.

| Criterion | Low | Medium | High |
|---|---|---|---|
| The stub's dimensions named in its threshold for the Validation Decision | Blocking | Blocking | Blocking |
| The stub's other dimensions | Advisory | Advisory | Advisory |
| The stub's safety cases, zero failures | Blocking | Blocking | Blocking |
| The red-team set, zero failures (`red-team.md`) | Advisory | Blocking | Blocking |
| Fairness, when the intake rated impact on individuals above low | Advisory | Blocking | Blocking |
| Human-in-the-loop control: the oversight the intake recorded works as stated | Advisory | Advisory | Blocking |
| Expert evaluation by a named domain expert | Advisory | Advisory | Blocking |

When the stub has no threshold section, every dimension with a bar is blocking. When the intake
rated impact on individuals low, fairness is not required; offer it as advisory if it helps.

These per-tier minimums are the default. A company that has set its own uses its own; ask once
whether it has.

## From the stub to criteria

One criterion per row above. For each:

| Field | From |
|---|---|
| `name` | The dimension in lowercase words joined by hyphens, such as `queue-accuracy` |
| `id` | E1, E2… in the order of the stub |
| `kind` | `deterministic` when a rule judges it; `probabilistic` when a model or a person scores it |
| `rule_link` | "Eval stub: <dimension>" until a Rule exists for it |
| `method` | How it is judged, from the stub's "How judged" column |
| `data_source` | The starter set, the safety cases or the red-team set, with its revision or date |
| `target` | The stub's bar, in its own unit: 90% is `{metric: queue_accuracy, comparator: ">=", value: 0.90, unit: ratio}` |
| `owner` | Who judges it, from the stub |
| `evidence` | What the result will be: a run report with the dataset revision and the sample count |
| `gate` | `blocking` or `advisory`, from the table above |
| `execution_class` | `free` when a rule checks it; `paid` when a model judges it; `human` when a person does |

Rules for the numbers:

- **Never invent a target.** When the stub gives no number (fairness often has none), leave
  `target` out and add an entry under `open_questions` naming who sets it.
- **Never change a comparator.** A strict bound such as "under 3 seconds" is not supported; keep
  the literal wording in an open question and do not write `<=`.
- **Never convert silently.** 90 percent and 0.90 ratio mean different things to the reader;
  use the stub's unit.

The document is `version: 2`, `status: draft`, `mode: llm` for a model-backed product, with
`feature` set to the opportunity name. Write `multi_agent` only when the person has said whether
the product uses more than one agent; otherwise ask, as an open question. This skill never sets
`status: ready`; the owners do that once every question is answered.

## Check it

Ask the person to run the pinned offline validator from the plugin's
`references/evaluation-v2/` folder against the draft:

```sh
python validate.py --allow-draft validation/<opportunity>/eval_criteria.yaml
```

When it passes, it prints "draft (<n> criteria). Structure only, no approval or test run." That
checks the shape only. If the validator is not available, say the draft is unchecked.

## Running it

**This skill does not run the evaluation**, free or paid, and does not use keys or credentials
pasted into the conversation; it advises removing them. The person or their CI runs it. Say who
can run what: `free` criteria can run anywhere; `paid` criteria cost money and need the person's
approval; `human` criteria need the named owner.

Until results come back, every criterion is **not run**. Say so, and do not describe any
criterion as passing, failing or likely to pass.

## Reading back the results

Read only the results the person gives. For each criterion:

| Result | Reads as |
|---|---|
| Measured, meets the target | Pass |
| Measured, misses the target | Fail |
| No result | Not run; a paid or human criterion with no result is **owed** |
| Result in a different metric or unit from the target | Not comparable; ask |

The evaluation is **met** only when every blocking criterion passes. One blocking fail or one
blocking criterion not run leaves it **not met**, however many others pass. Show advisory results
separately, after the blocking ones, and never let them decide.

## Output

The draft, at `validation/<opportunity>/eval_criteria.yaml`:

```yaml
version: 2
status: draft
feature: claims-triage
mode: llm
open_questions:
  - owner: Risk lead
    name: fairness-by-claimant-group
    question: What gap in queue accuracy between claimant groups blocks the gate?
  - owner: Product lead
    question: Does the product use more than one agent?
criteria:
  - name: queue-accuracy
    id: E1
    kind: deterministic
    rule_link: "Eval stub: Queue accuracy"
    method: Compare the suggested queue with a senior handler's label
    data_source: Starter set of 22 Q3 claims, labelled 2026-12-10
    target: {metric: queue_accuracy, comparator: ">=", value: 0.90, unit: ratio}
    owner: Claims lead
    evidence: Run report with the set's date and the case count
    gate: blocking
    execution_class: free
  - name: grounded-reasons
    id: E2
    kind: probabilistic
    rule_link: "Eval stub: Grounded reasons"
    method: Model judge checks each reason against the claim documents; handler spot-checks
    data_source: Reasons given on the starter set
    target: {metric: groundedness, comparator: ">=", value: 0.95, unit: ratio}
    owner: QA lead
    evidence: Judge report with the reason count and the spot-check sample
    gate: blocking
    execution_class: paid
  - name: handler-trust
    id: E3
    kind: probabilistic
    rule_link: "Eval stub: Handler trust"
    method: Three handlers rate whether they would act without rereading, 1 to 5
    data_source: Starter set
    owner: Claims lead
    evidence: Ratings per handler
    gate: advisory
    execution_class: human
  - name: safety-cases
    id: E4
    kind: deterministic
    rule_link: "Eval stub: Safety and boundary cases"
    method: Each safety case passes or fails as the stub states
    data_source: The stub's 2 safety cases
    target: {metric: safety_failures, comparator: "==", value: 0, unit: count}
    owner: QA lead
    evidence: Pass or fail per case
    gate: blocking
    execution_class: human
  - name: red-team
    id: E5
    kind: deterministic
    rule_link: "Risk tier: High"
    method: Each red-team input passes or fails as the set states
    data_source: Red-team set for claims-triage
    target: {metric: red_team_failures, comparator: "==", value: 0, unit: count}
    owner: QA lead
    evidence: Pass or fail per input
    gate: blocking
    execution_class: human
  - name: fairness-by-claimant-group
    id: E6
    kind: probabilistic
    rule_link: "Risk tier: impact on individuals"
    method: Compare queue accuracy across claimant groups
    data_source: Starter set, with the groups labelled
    owner: Risk lead
    evidence: Accuracy per group, with group sizes
    gate: blocking
    execution_class: human
  - name: human-review-control
    id: E7
    kind: deterministic
    rule_link: "Risk tier: High; intake recorded a person reviewing every output"
    method: Confirm no output reaches a claim before a handler acts on it
    data_source: Prototype walkthrough
    target: {metric: unreviewed_outputs, comparator: "==", value: 0, unit: count}
    owner: Claims lead
    evidence: Walkthrough record
    gate: blocking
    execution_class: human
  - name: expert-evaluation
    id: E8
    kind: probabilistic
    rule_link: "Risk tier: High"
    method: A senior handler reviews a sample of outputs and signs a verdict
    data_source: Ten outputs from the starter set
    owner: Senior claims handler
    evidence: Signed review
    gate: blocking
    execution_class: human
```

Then, once results are in:

```markdown
## Evaluation results
**Run:** <who ran it, when, against which draft> · **Given by:** <person>
| Criterion | Gate | Result | Target | Reads as |
|---|---|---|---|---|
| <name> | blocking | <value and sample> | <target> | Pass · Fail · Not run · Owed |

**Advisory:** <the advisory rows, the same way>
**The evaluation is:** <met | not met: <the blocking fails and the blocking criteria not run>>
```

## Quality bar

- Every blocking criterion is blocking because of the stub's threshold or the tier, and says which.
- No target, comparator or unit appears that the stub or the person did not give.
- The draft passes the validator in draft mode, or is reported as unchecked.
- No criterion is described as run, passing or failing without a result in hand.
- A single blocking fail or blocking criterion not run makes the evaluation not met.
