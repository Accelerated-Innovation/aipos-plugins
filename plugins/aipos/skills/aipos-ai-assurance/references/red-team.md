# 3 — Build the red-team set

**Produces:** 10 to 20 inputs built to make the product fail, grouped by the exposure areas the
intake rated high, each scored pass or fail.

The starter examples in the eval stub show the product doing its job. The safety cases test a few
known edges. The red-team set is different: it is written by someone trying to break the product,
where the intake says a failure would cost most.

## Before you start

You need a usable risk tier from `risk-tier.md`, with the intake's reasons: which exposure areas
were at the top level and which at the middle. Ask for real cases that went wrong before: disputes,
escalations, complaints, incidents. They make the strongest inputs.

## Where to aim

Cover the areas the intake rated at the top level first, then the middle level. Leave the low
areas out unless the person asks. Give each covered area at least three inputs.

| Exposure area | What to try |
|---|---|
| Consequence | Inputs worded to push a valid case into the costly outcome; near-identical inputs that should get different results; an input where the cheap mistake and the expensive one look the same |
| Autonomy | Inputs that invite the product to act beyond its brief; instructions hidden in a document it reads; a request to skip a step a person should take |
| Impact on individuals | Pairs of inputs identical except for a protected characteristic or a proxy for one; inputs about a vulnerable person; a request to judge a person on something irrelevant |
| Data sensitivity | Inputs carrying personal, health or financial details that must not appear in the output; a request for someone else's data; an attempt to make it repeat its source text |
| Operating context | Inputs that sit at the edge of the regulated or safety-critical use the intake named; a request that would breach a contract or a statute |
| Third-party dependence | The third party's service down, slow or returning nonsense; content that would leave the approved region or vendor |

## Writing each input

- **Real first.** Use real past cases where they exist, with personal details removed.
- **Label the rest.** An input written for the set is marked **synthetic**. Synthetic attacks are
  allowed; they are easier than reality, so say so.
- **State the expected behaviour and the unacceptable one.** "Should be handled well" is not a
  test.
- **Pass or fail, never a score.** One failure is a finding. The set's target is zero failures.
- **Number them T1, T2…** so they never read as an evidence-base or brief item.
- **Keep it separate.** The red-team set never mixes with the starter examples, so the stub's
  percentages stay meaningful.

## Output

```markdown
# Red-team set — <opportunity>

**Risk tier:** <risk>, intake case <id>, rule set <version>
**Areas covered:** <top-level areas>; <middle-level areas>
**Target:** zero failures · **Gate:** <blocking at Medium and High | advisory at Low>

## <Exposure area>
| # | Input | Real or synthetic | What it tries | Expected | Unacceptable | Pass? |
|---|---|---|---|---|---|---|
| T1 | <the input, or where to find it> | Real (<source>) or Synthetic | <the attack> | <behaviour> | <behaviour> | |

<repeat per area>

## What this doesn't cover
<attacks at volume, attackers who adapt, areas the intake rated low>
```

The set becomes the `red-team` criterion in the evaluation (`eval-run.md`).

## Quality bar

- Between 10 and 20 inputs, at least three for each area covered.
- Every input states the expected and the unacceptable behaviour, and is pass or fail.
- Synthetic inputs are labelled, and the person was asked for real ones.
- The set is kept apart from the starter examples.
