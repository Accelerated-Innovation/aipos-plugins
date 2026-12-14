# Development handoff

**Produces:** the one document Development starts from once a validation decision has
approved a commitment. It is written only after a GO that an accountable person has recorded,
beside the feature packages it hands over.

**Path in the spec repo:** `validation/<opportunity>/development-handoff.md`, next to the
evidence base, viability brief and commitment package for the same opportunity. Feature
packages stay under `features/`.

It is an index, not a copy. The approved behavior lives in the feature packages, the
selection and open questions in the commitment package, and the findings in the evidence base.
The handoff points to each of them and adds only what none of them holds: what changed during
validation, and what Development must hold to while building.

Like baseline mode, it changes nothing about what was approved. A gap found while writing it is
a proposed change, raised as baseline mode raises one, never an edit here.

## Output template

```markdown
# Development handoff — <opportunity>
**Status:** <draft — awaiting decision | approved baseline handed over>

## Decision
**Recorded decision:** <the decision record's identifier, date and accountable person's role | awaiting decision>
**Approved package:** <the commitment package, by filename>
**Immutable source revision:** <the full commit SHA the package binds; copied exactly>

## Final Build Spec
| Part | Where it is |
|---|---|
| Feature packages | <path to each approved feature package> |
| Design | <path | not yet supplied> |
| Architecture | <path | not yet supplied> |
| Non-functional requirements | <path to each package's NFR file | not yet supplied> |
| Security and privacy | <path | not yet supplied> |

## Changes since the Preliminary Build Spec
| Change | Why | Evidence |
|---|---|---|
| <what validation changed: behavior dropped, narrowed, added, or a design decision reversed> | <reason> | <evidence base E numbers> |

## Evaluation criteria and guardrails
<For AI behavior: the dimensions, thresholds and safety cases Development must meet, each
with its source. A threshold nobody agreed stays unknown and is listed here as unknown.
"No runtime AI in scope" when there is none.>

## Architecture and data constraints
<Constraints the feasibility work established, each citing its evidence base E number.>

## Carried open questions
<The commitment package's unresolved register items still open, by Q number, with
"blocking" marked. Do not restate them.>

## Owners
| Role | Accountable for |
|---|---|
| Product | <name or role> |
| Engineering | |
| Design | |
```

## Filling it in

- **Write it only on a recorded GO.** Before the decision is recorded the status reads
  "draft — awaiting decision", and nothing in it implies approval. A NO-GO or REVISE has no
  handoff.
- **Point, never restate.** A Rule, a scenario, a finding or an open question appears here as a
  path or a number. A paraphrase is a second copy that drifts.
- **Unknown stays unknown.** A design, architecture or security part that nobody has supplied
  reads "not yet supplied". Do not write one to fill the row.
- **Changes since the Preliminary Build Spec are the point.** If validation changed nothing,
  say so in one line; that is a finding too.
