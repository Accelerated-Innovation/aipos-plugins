# 8 — Pilot agreement

**Retires:** *Will the solution actually solve it?* — in real work, with real customers, over
weeks rather than a session.
**Produces:** a draft agreement to take to the design partners, with every success criterion
tied to a decision rule.

A pilot is the most expensive experiment in the Validate phase and the easiest to run without
learning anything. Partners are pleased to be asked, the team is pleased to be building, and
at the end everyone agrees it "went well". A pilot settles something only when, before it
starts, everyone has agreed what result would mean stop.

The skill drafts the agreement. The person agrees it with the partners, and Legal & Compliance
review the data and exit terms. This skill never marks it agreed on its own, never writes legal
clauses, and never fills in a term nobody has supplied.

## Where it comes from

- **A Solution Framing canvas** often recommends the pilot. Cite its recommendation as the
  agreement's origin. A canvas Proceed is a decision to run the plan, not a Validation Decision:
  never carry it into the agreement, or anywhere else, as a GO.
- **The evidence base** says what is still unsettled. The pilot is worth running for the
  unverified claims (`U`) and contradictions (`C`) that only real use can settle. Read it first
  (`references/evidence-base.md`). With no evidence base, tie each criterion to one of the three
  questions the Validation Decision answers, and say that the evidence base is missing.

## Interview the PM

1. **What would the pilot settle that a session or a demand test can't?** Name the claims or
   contradictions. If a cheaper artifact would settle them, say so once and name it.
2. **Who are the partners, and why them?** Selection criteria first, then names. A partner
   chosen because they are friendly is a partner whose result will be friendly.
3. **What is in scope, and what is not?** The capability, the users at each partner, the
   workflows, and what the partner will not get.
4. **What result would make you stop?** For each criterion, the strong and the weak threshold
   and what happens at each, stated before the pilot starts. A threshold chosen afterwards is
   a rationalisation.
5. **How long, and does it fit the mandate?** Start, end, and checkpoints, against the budget
   and horizon.
6. **What data moves, and what happens at the end?** What the partner shares, for what purpose,
   who sees it, how long it is kept, and how either side leaves. Whatever the PM does not know
   stays open.

Ask only for what the material does not already answer.

## Output template

```markdown
# Pilot agreement — <capability> with <partners>
**Status:** Draft for agreement
**Origin:** <e.g. Solution Framing canvas `<slug>` — Proceed (run a pilot) recommended to <owner>; or none>

## Evidence base
<the evidence-base header from evidence-intake.md>
**Mandate cost:** <plans: <n> partners and <duration>, against the budget and the horizon — the end date inside the horizon: <yes | no, by <n> days> | none declared>

## Hypothesis
If <partners' users> use <capability> in <their real work> for <duration>, then <observable
change>. [E/I/A]

## Partners and why them
| Partner | Users in the pilot | Why them | Terms that differ | Status |
|---|---|---|---|---|
| <name> | <n, roles> | <the selection criterion they meet> | <none, or which> | Draft for agreement |

## Scope: in and out
- **In:** <capability, workflows, users>
- **Out:** <what the partner will not get, and what the pilot does not test>

## Success criteria and decision rule — set before the pilot starts
| # | Settles | Measure | Strong | Weak | At strong | Between | At weak |
|---|---|---|---|---|---|---|---|
| S1 | <U2, C1, or one of the three questions> | <precise definition> | <threshold> [A] | <threshold> [A] | <action> | <action> | <stop, or not proceed> |

## Duration
- **Start / end:** <dates>
- **Checkpoints:** <mid-pilot review date>
- **Stop early when:** <a guardrail breaks — never on a good early result>

## Data terms — for Legal & Compliance
- **Shared by the partner:** <what>
- **Purpose:** <only the pilot's measures>
- **Who sees it:** <roles>
- **Kept for:** <period | open>
- **Personal data:** <yes, which | no> — <privacy review needed | not needed>

## Exit terms — for Legal & Compliance
- **Either side may end it by:** <notice | open>
- **At the end:** <what happens to access and to the partner's data | open>
- **After the pilot:** <conversion, extension or none — decided after the review, not here>

## Open terms
| Term | Question | Who answers |
|---|---|---|
| <retention, liability, price…> | <what we need to know> | <Legal & Compliance, the PM, the pricing work> |

## What this can't prove
<Say it plainly. Two partners are not a market. A partner who was chosen for enthusiasm, or
who gets the product free, overstates willingness to pay. Weeks of use are not a year.>
```

## When the person says it was agreed

Change a partner's status only when the person says that partner agreed, and only for that
partner: **Agreed with <partner> on <date>, as stated by <person>**. Interest on a call, a
friendly email or "they liked it" is not agreement; keep the draft status and ask. Never add a
signature or call the agreement signed. The agreement as a whole is agreed when every partner in
it is.

## The arithmetic, plainly

With two partners and a dozen users, a single enthusiastic team can carry the average. Set
thresholds per partner where the partners differ, and say in **What this can't prove** that the
result is a reading of these partners, not of the market. If the criterion needs more users than
the partners have, say so before the pilot starts and pick a measure that the pilot can settle.

## Price and money

A paid pilot's price, discount and conversion terms are pricing questions. Leave them as open
terms pointing to the willingness-to-pay work; never set a price to make the draft look
complete.

## GenAI angle

- **Novelty wears off in weeks.** Measure the last weeks, not the first, and say so in the
  criteria.
- **Reliance, not use.** For a model-based feature, the telling measure is often how often users
  act on its output without checking or correcting it.
- **Partner data meets the model.** Say in the data terms whether partner data goes to a model
  provider, whether it is kept or used for training, and mark it for privacy review.

## Quality bar

Before handing it over, check:

- Every success criterion names what it settles, a measure, both thresholds and an action for
  each reading, and at least one action is to stop.
- Thresholds the PM has not supplied are proposals marked `[A]`, not agreed numbers.
- No term is invented: price, retention, liability and notice stay open until someone supplies
  them.
- The status is Draft for agreement unless the person has said a partner agreed, and the data
  and exit terms are marked for Legal & Compliance.
- The mandate cost line says whether the pilot ends inside the horizon. A pilot that does not fit
  is drafted and reported, never refused and never quietly shortened.
- Running the pilot and reviewing it with the partners are not drafted here.
