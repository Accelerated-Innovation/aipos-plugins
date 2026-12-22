# 1 — Read the risk tier

**Produces:** the risk tier block that every other piece of work in this skill starts from, or a
plain statement that there is no tier yet.

The company's use case intake decides the tier. This reference is about reading its outcome
faithfully: what it says, whether it can be used, and whether it still describes the product.

## What an intake outcome holds

| Field | Values | What it is used for here |
|---|---|---|
| Intake case | The company's id, such as UC-26-0042 | Cited so a reviewer can find the full working |
| Rule set and version | The company's rule set name and version | Cited: outcomes from different versions are not compared |
| Materiality | Material · Manual review · Pending · Not material · Incomplete | Whether the outcome is decided |
| Risk | Low · Medium · High · Pending · Incomplete | **The risk tier** |
| Evidence required | Light · Standard · Deep · Light review · None required · Not yet decided | Recorded with the tier |
| Specialists | The functions the answers bring in, such as Risk, Legal, Privacy, Data lead, Security | Who signs the conformance check |
| Route | Design backlog · Light review · Proceed under playbook · Delivery backlog · Awaiting decision | Where the intake sent it |
| Reasons | The intake's own explanation: which exposure areas are high, what makes it material | Which areas the red-team set covers |

The exposure areas the intake weighs are **consequence**, **autonomy**, **impact on individuals**,
**data sensitivity**, **operating context** and **third-party dependence**, together with the human
oversight around them. The reasons say which were high.

## Getting the outcome

Ask for it once, plainly:

> Which intake case is this, and what was its outcome? I need the risk, materiality, evidence
> required, specialists, and the reasons it gave. An export or a screenshot of the outcome is fine.

- When the opportunity engine is connected and holds the intake outcome, read it from there and
  say so.
- When the company runs the intake by hand, take the outcome as the person gives it and note who
  gave it: "as stated by <person>".
- When the use case has not been through intake, say so and stop here: the person runs the intake
  and comes back with the outcome.

**Never** work out a tier from a description, ask the intake's questions, score answers, or offer
a "likely", "provisional" or "probably" tier. A guessed tier makes every later step look grounded
when it is not.

## Can the tier be used?

| Materiality | Risk | The tier is | The check says |
|---|---|---|---|
| Material or Not material | Low, Medium or High | Usable | Continue |
| Manual review | any | Held for the AI Accountable Owner | Not met: the intake is held for the AI Accountable Owner's decision |
| Pending | any, usually Pending | Held for a specialist | Not met: a specialist must confirm the operating context in the intake |
| Incomplete | Incomplete | Not decided | Not met: the intake is incomplete |
| No outcome | — | Missing | Not met: no risk tier; run the intake |

A held or missing tier is never treated as Low, even when the person is sure it is low. Their
view belongs in the intake, as an answer or as the owner's decision, where it is recorded and
can be reviewed.

## Has the product changed since intake?

The intake assessed the product as it was described then. Prototypes grow. Before using an
outcome, compare what the product does **now** with the answers the intake recorded:

| Ask | It has changed when |
|---|---|
| What does it **decide**? | Its output now makes or executes a decision that a person used to make |
| What does it **do**? | It now writes to a system, acts, or starts actions, where it used to read or draft |
| What does it **access**? | It now uses more sensitive data, or a new or different third party |
| **Who** does it affect? | It now reaches customers, more people, or decisions about individuals |
| Who **reviews** it? | A person no longer reviews every output before it has an effect |

When the intake's answers are not to hand, ask the person whether any of these changed.

If anything is more than the intake assessed:

- Name the specific difference: what the intake recorded, and what the product does now.
- Say the use case **goes back through intake**, because what it decides, does or accesses has
  changed.
- The conformance check is **not met** until a new outcome is given.
- Do not work out the new tier, and do not let the old outcome stand for the changed product.

A change that makes the product do less needs no new intake; record it in the change line.

## What to cite, and what never to copy

Cite the intake case, the rule set and its version, the outcome fields and the reasons the intake
gave. Point reviewers to the intake for the full working.

Never copy the company's questionnaire, option scores, thresholds or rules into any document,
even when asked to "show how the tier was worked out". They are the company's own, they change
by version, and a copy goes stale the day the rule set is republished.

## Output

```markdown
## Risk tier
**Intake case:** <id> · **Rule set:** <name>, version <version> · **Source:** <engine | as stated by <person>, <date>>
**Risk:** <Low | Medium | High> · **Materiality:** <value> · **Evidence required:** <value>
**Specialists:** <list>
**Why, per the intake:** <the reasons it gave: the high exposure areas, what makes it material>
**Still stands:** <yes: nothing it decides, does or accesses has changed | no: <what changed>; back through intake>
**Usable:** <yes | not met: <reason from the table>>
```

When there is no outcome, write the block with **Usable:** not met, and leave the other fields
empty rather than filled with guesses.

## Quality bar

- The risk in the block is exactly the intake's, never one the skill worked out.
- A held, incomplete or missing outcome reads as not met, with the step that unblocks it.
- A product that grew since intake is sent back, with the specific difference named.
- Nothing from the company's rule set is reproduced beyond the outcome and its reasons.
