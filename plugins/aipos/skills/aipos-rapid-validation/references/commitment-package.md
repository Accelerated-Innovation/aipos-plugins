# Commitment package

**Produces:** the exact proposed commitment the validation decision is made against, as its
own document. Written only when the viability brief recommends GO.

**Path in the spec repo:** `validation/<opportunity>/commitment-package.md` (see
`references/record-writeback.md`, "The spec repo").

The rules for assembling it (what it carries, what blocks, and the three states) are in
`SKILL.md`, "The commitment package". This file is its format. The viability brief points to
this document; it does not contain it.

## Output template

```markdown
# Commitment package — <opportunity>
**State:** prepared — not approved
**Commitment readiness:** <ready | not ready for commitment — n blocking items in the unresolved register>

## Bindings
**Problem:** <problem identifier, copied exactly from the evidence base | unknown>
**Decision thread:** <thread identifier, copied exactly from the evidence base | unknown>
**Opportunity ref:** <opportunity identifier, copied exactly from the evidence base; for a proposed problem, its problem identifier | unknown>
**Evidence:** <the evidence base and any study artifacts, by filename or identifier>
**Source key:** <source key the references below use>
**Immutable source revision:** <full commit SHA the selection resolves against; unknown if absent>

## Selected Rules
- <source-key>/<feature-key>#rule:<slug>

## Selected scenarios
- <source-key>/<feature-key>#scenario:<slug>

## Exclusions and reasons
| Excluded | Reason |
|---|---|
| <qualified reference, or prototype-only behavior by name> | <why it was not selected; may cite the viability brief, without repeating it> |

## Unresolved register
| # | Open question | Blocking? | Why | What would settle it |
|---|---|---|---|---|
| Q1 | | Blocking / Not blocking | | |

## Evidence that bears on the selection
**Contradicting evidence:** <evidence base C numbers, e.g. C1, C3 | none recorded>
**Unverified claims:** <evidence base U numbers | none recorded>

## Authority and next action
<The current state only, then later states conditionally: submitting this package would make
it awaiting decision; it becomes approved only when an accountable person records a decision,
through an authenticated interface, binding this exact revision and selection. Name that
interface if known; if it is unavailable, say so as a limitation.>

**What this package retires:** <the scope-and-handoff gap only. It does not independently
establish that the problem is real, the solution works or delivery is feasible.>
```

## Filling it in

- **Nothing is restated.** The business case, the findings and the scope rationale stay where they
  are owned. The package names them by file and by item number.
- **Open questions are numbered `Q1`, `Q2` …** and the numbers are permanent. The viability brief's
  gap and risk log cites them; it does not keep its own copy. When a question comes from a feature
  package's own unresolved register, name it with the feature key in front (`FEATURE-x U1`), so it
  is not read as an evidence-base number.
- **Contradicting evidence and unverified claims are cited by their evidence-base number.** When no
  evidence base exists, carry each one here in full under the same heading, attributed and marked
  unverified where it is. Dropping one to keep the package short is never the fix.
- **The three identifiers come from the evidence base header,** character for character. They are
  what the decision is recorded against, so a package missing one cannot be committed: write it as
  unknown and set readiness to **not ready for commitment**. For an internal idea with no problem
  in the graph yet, the route that proposes it is `references/internal-idea-entry.md`.
- **If the selection or the revision is missing,** keep those fields unknown, set readiness to
  **not ready for commitment**, and say the handoff is incomplete. Route to `aipos-feature-create`
  opportunity mode, then `aipos-feature-refine`, to draft and refine the behavior first. Never
  invent an identifier or a revision.
- **A NO-GO or REVISE has no package.** There is nothing to commit; the viability brief records what
  happens next.
