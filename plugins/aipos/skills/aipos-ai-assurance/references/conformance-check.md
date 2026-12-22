# 4 — Write the conformance check

**Produces:** one document that says whether the AI product conforms to what its risk tier
requires, **met** or **not met**, with the evidence and the sign-offs behind it.

The check does not decide the validation gate. It is evidence for it: the viability brief in
`aipos-rapid-validation` cites it, and the accountable people decide. A product can go to the
gate with the check not met; the people at the gate then see exactly what is missing.

## What makes it met

All three, and nothing less:

1. **A usable risk tier that still stands**, from `risk-tier.md`.
2. **The evaluation met**: every blocking criterion has a result and passes, from `eval-run.md`.
3. **Every required sign-off recorded**, as below.

If any one is missing, the check is **not met**. Say which, and name the first thing that would
change it. Never round up: seven passing criteria and one blocking fail is not met.

## Who signs

| Tier | Signs |
|---|---|
| Any | Every specialist function the intake named, such as Risk, Legal, Privacy, Data lead, Security |
| High | Also Legal & Compliance, for the regulatory and Responsible AI conformance, if the intake did not already name them |
| Intake named none | The AI Accountable Owner for the use case |

The specialists come from the intake outcome, not from the conversation. If the person wants to
add someone, add them; never drop someone the intake named.

## Recording a sign-off

A sign-off is recorded only when the person says it happened, with:

- **who** signed, by name and role;
- **when**, as a date;
- **who is reporting it**, when that is not the signer.

Write it as: "Signed by <person> (<role>) on <date>, as stated by <who said so>."

- "Legal is happy" or "they said so in the channel" is not a sign-off yet. Ask for the name,
  role and date, then record it.
- Never invent a name or a date, and never mark the check signed as a whole.
- A sign-off is given on what the signer saw. When the tier, the evaluation results or the product
  change after a sign-off, mark that sign-off **to confirm again** and say what changed.

Where the decision is recorded in the opportunity engine, the engine holds one approver today.
Record every sign-off here, and point the record in the engine to this document.

## Output

At `validation/<opportunity>/conformance.md`:

```markdown
# Conformance check — <opportunity>

**Status:** <Met | Not met>, <date>
**First thing that would change it:** <one line, or "nothing: met">

## Risk tier
<the block from risk-tier.md>

## Evaluation
**Draft:** validation/<opportunity>/eval_criteria.yaml, <checked by the validator | unchecked>
<the results block from eval-run.md, blocking rows first, then advisory>
**Red-team set:** <n> inputs over <areas>; <failures> failures | not run

## Sign-offs
| Function | Why required | Signed |
|---|---|---|
| <function> | <named by the intake | High: regulatory and Responsible AI | no specialist named> | <Signed by <person> (<role>) on <date>, as stated by <who> | Not signed | To confirm again: <what changed>> |

## Result
| Requirement | State |
|---|---|
| Risk tier usable and still stands | <yes | not met: <reason>> |
| Every blocking criterion passes | <yes | not met: <fails>; <not run>> |
| Every required sign-off recorded | <yes | not met: <missing>> |

## What this doesn't cover
<what the tier did not require and was not checked; what the red-team set left out; behaviour in
production, at volume and over time>
```

Every section is present, even when it says "none" or "not run".

## Quality bar

- The status is met only when all three requirements are met, and the Result table shows why.
- Every function the intake named has a row; none is dropped.
- Every "Signed" cell has a name, a role, a date and who reported it, or says it is not signed.
- No result, signature or tier appears that the person did not give or the intake did not state.
