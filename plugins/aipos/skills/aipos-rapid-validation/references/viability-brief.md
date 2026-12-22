# 7 — Viability brief

**Produces:** the viability brief supporting a **Validation Decision** — go,
no-go, or revise. On GO it points to the commitment package, which is written as its own
document.

**Path in the spec repo:** `validation/<opportunity>/viability-brief.md` (see
`references/record-writeback.md`, "The spec repo").

This is not the seventh item on a list. It is the Validate phase's primary output and the hard gate
between Build-to-Learn and Build-to-Earn. Behavior is drafted and refined during
validation, so the decision can bind an exact selected scope. This skill prepares
the evidence and package; the accountable person records approval through the
authoritative interface. Everything else in this skill feeds that decision.

Treat it accordingly. The brief is decision-grade, not ceremonial: someone reads it and
commits or declines production engineering capacity.

## Before you start

Ask what evidence exists, then say plainly what's thin. A viability brief assembled over
gaps is still worth writing — but only if the gaps are visible in it. A brief that reads
as confident when three of its four legs are assumption is the most dangerous artifact this
skill can produce, because it travels further than the person who wrote it and gets quoted
by people who never saw the evidence.

**What this decides.** GO / NO-GO / REVISE is a production-investment decision, taken on the
evidence the validation work produced. A Solution Framing canvas's Proceed / Pivot / Park is a
different decision — whether to run a validation plan at all — made before any of it ran. Cite a
canvas recommendation as the brief's origin, never as its answer: a Proceed with the pilot still
unrun is not evidence for GO, however strong the canvas looks.

If the honest answer is *we don't know enough to decide*, that is a legitimate output.
Write **revise** and name the one or two things that would settle it. If useful, propose
an explicitly unagreed effort estimate; leave unknown dates and budgets unknown.

## The three questions

The decision must answer all three. The brief is organised around them because that is what
makes it readable by someone who wasn't in any of the sessions.

1. **Is the problem real and worth solving?** — interview guide, problem sizing
2. **Will the proposed solution actually solve it?** — prototype, demand test, eval stub
3. **Is it technically and economically feasible within acceptable constraints?** —
   feasibility spike, including data and context readiness

For each, state the answer, the evidence behind it, and your confidence. Where there is no
evidence, say so in the same voice — an empty cell is information.

## Output template

The brief owns the recommendation and nothing else. The evidence lives in the evidence base
(`references/evidence-base.md`) and the proposed commitment in the commitment package
(`references/commitment-package.md`); the brief points to both and cites their item numbers
instead of restating them. If no evidence base exists yet, build it first from what the PM
has, and deliver the two together; the brief cannot cite findings that are written nowhere.

```markdown
# Viability brief — <opportunity>
## Validation Decision recommendation: **GO / NO-GO / REVISE**
**Decides:** production investment, on the evidence base
**Authority:** <recommendation only; cite an actual recorded decision separately if supplied>
**Origin:** <e.g. Solution Framing canvas `<slug>` — Proceed (run the pilot) recommended to <owner>; or none>
**Evidence:** <evidence base, by filename, as of <date>>

<One paragraph. The decision, the single most important reason for it, and the biggest
risk being accepted by making it. Someone should be able to read only this and act
correctly. If there was a mandate, one sentence on whether it held — and if validation
exceeded it, by how much and why that was the right call.>

---

## 1. Is the problem real and worth solving?
**Answer:** <yes / no / partly> · **Confidence:** <high / medium / low>
**Rests on:** <evidence base E numbers | no evidence — say so>

<What the findings add up to: size, who has it, what it costs them, what they do today.
Interpret; do not restate the findings themselves.>

**What would change this:** <...>

## 2. Will the proposed solution actually solve it?
**Answer:** <...> · **Confidence:** <...>
**Rests on:** <E numbers>

<What the prototype, demand and eval findings mean together — including whether users
trusted it, not just whether they completed the task.>

**What would change this:** <...>

## 3. Is it feasible and economic within acceptable constraints?
**Answer:** <...> · **Confidence:** <...>
**Rests on:** <E numbers>

<What the spike findings mean: data and context readiness, cost to serve at the volume the
sizing implies, the break point.>

**What would change this:** <...>

---

## Gap and risk log
| # | Gap or risk | Impact if wrong | Status | Owner |
|---|---|---|---|---|
| R1 | | | Open / accepted / retired | |

<Gaps in the evidence and risks accepted by deciding. Accepted risks are the honest part of
a go decision: list them, so that when one lands later it was a known bet rather than a
surprise. An open question about the behavior being committed is not written here; cite its
number in the commitment package's unresolved register (for example "see commitment
package Q2") so it is held in one place.>

## Output quality summary
<Where the eval stub landed, on which dimensions, and how the safety cases went. If no
stub was run and the feature is model-based, say so — it is a material gap in a go.
For an AI product, cite the conformance check from `aipos-ai-assurance` (risk tier, met or
not met, and what is missing). If there is none, say so — that is also a material gap.>

## Recommended MVP scope
**In:** <the capabilities that deliver the validated value>
**Out:** <the capabilities validation showed can wait, and the E numbers that say so>
**Why this line:** <...>

<Scope at the level of capabilities, not Rules or scenarios: the exact selection belongs to
the commitment package. Scope that narrowed because of what validation taught is the clearest
sign the work paid for itself. Say what changed and why.>

## Next
<GO: one line — "Proposed commitment: see the commitment package", by filename, and its
readiness (ready, or not ready with the number of blocking items). If behavior has not been
drafted or there is no immutable revision, say the package cannot be assembled yet and route
to `aipos-feature-create` opportunity mode, then `aipos-feature-refine`.
NO-GO or REVISE: complete the section below; there is no package.>

## If NO-GO or REVISE
**NO-GO — the assumption that failed:** <the one belief the evidence disproved, with its evidence-base numbers>
**REVISE — what must change:** <the one or two things, each with the evidence that calls for it>
**REVISE — where it goes back to:** <the validation question it reopens and the next artifact: re-test the problem (interviews, sizing), the solution (prototype, demand test, eval stub) or feasibility (spike)>
**Recorded in the graph:** <no — the graph cannot record a NO-GO or REVISE yet; handed to <role> to record when it can>
**What we learned that was worth the cost:** <...>
**What would have to be true to revisit:** <...>
**Where the evidence goes:** <the evidence base, by filename, so the next person doesn't redo this>

<A no-go that produces reusable learning is a successful Validate phase, not a failed one.
Failing here is what prevents failure in the much more expensive half that follows.>
```

## Writing the decision itself

- **Lead with it.** The decision goes in the first line, not the conclusion. Readers who
  stop after a paragraph should stop with the right answer.
- **Confidence is not optional.** A go at low confidence is a real and sometimes correct
  position — but it must be labelled, because it changes how much the organisation should
  bet.
- **Name what you're accepting.** Every go accepts risk. Listing it converts a future
  surprise into a recorded bet, and it is what makes the decision defensible later.
- **Don't let scope drift in.** If validation didn't test it, it doesn't belong in the MVP
  scope. The most common way a viability brief goes wrong is quietly restoring everything
  the prototype deliberately left out.
- **Revise is a real answer.** Under-used, because it feels indecisive. It is usually the
  most accurate one: the problem is real, the solution isn't right yet, and here is the
  narrower thing worth testing next.

## After the decision

Remind the PM once:

> Record the decision and its evidence against the opportunity — with a verdict and a
> signal strength — so the discovery engine picks it up and the next person doesn't redo
> this work.

Offer to write it back unless already declined or explicitly authorized for this artifact
and destination. A prepared write-back entry is not evidence of a recorded decision.

**If there was an Exploration Decision, close its loop too.** The mandate came out of a
planning session; the next session's gap analysis reads funnel signals, and an explored
problem that never reports back looks identical to one that was never explored. So the
second destination is the decision record itself, through the same governed door Continuous
Discovery named. What goes there, in one entry:

```
Exploration Decision:  <ref>
Validation Decision:   go | no-go | revise · confidence <high / medium / low>
Budget used:           <used / declared> · horizon <met / passed by n days>
Evidence:              <the artifacts, by filename, attached or linked to the opportunity>
Next:                  <Development handoff | what would have to be true to revisit>
```

Same rules as every write: respect the user's existing authorization or refusal; where the
skill cannot write to that door, hand the PM the exact text and the exact destination. See
`references/record-writeback.md`, "The decision record".
