---
name: aipos-ai-assurance
description: "Check an AI product against its risk tier before the validation gate: read the tier from the company's use case intake, turn the eval stub into an evaluation whose blocking criteria follow the tier, build the red-team set, read back results, and write the conformance check for the named specialists to sign. Use for AI evaluation, red-teaming, fairness, human-in-the-loop controls and Responsible AI conformance in Validate. Never works out a tier, runs an evaluation, or records a signature it was not told about."
---

# AI Assurance

This skill helps a product team show, before the validation gate, that an AI product has been
evaluated and checked against the controls its risk tier requires. It works in the Validate
phase's **test** stage: evaluating the AI's behavior and safety, and confirming regulatory and
Responsible AI conformance for the tier.

Its output is one answer, **met** or **not met**, with the evidence behind it. The decision at the
validation gate belongs to the accountable people, never to this skill.

## Where the tier comes from

The company assesses every AI use case through its **use case intake**. The intake runs the
company's own rule set and records an outcome: the risk (Low, Medium or High), whether the use case
is material, the depth of evidence needed, the specialists who must look at it, and where it goes
next. That outcome is the risk tier. There is one model, and it is the company's.

This skill **reads** the outcome. It never works out a tier, never asks the intake's questions
itself, and never scores answers. A company that runs the intake in the opportunity engine has the
outcome in the graph; a company that runs it by hand brings the outcome to the conversation.
Either way, the tier is only as good as the intake that produced it.

Name these stages and activities in plain language. Never number them.

## What belongs to other skills

- **The eval stub** (what good means, the starter examples, the threshold) is
  `aipos-rapid-validation`'s. This skill starts from it and never rewrites its numbers.
- **Production evaluation criteria** for the committed feature are `aipos-feature-create`'s.
  What this skill evaluates is the prototype, before the gate. Its results are evidence the
  feature work can carry forward.
- **The intake itself**, its questions, scores and rules, is the company's. This skill cites the
  outcome and points to the intake for the working.
- **The Validation Decision** is assembled by `aipos-rapid-validation` and made by people.

## Rules that hold everywhere

1. **No tier, no check.** Without an intake outcome, or with one that is still held (Pending,
   Manual review or Incomplete), the conformance check is **not met: no risk tier**. A missing
   tier is never treated as Low, and never given a "likely" or "provisional" value.
2. **A changed product goes back to intake.** If the product now decides, does or accesses more
   than the intake assessed, the old outcome no longer stands. Say what changed, send it back
   through intake, and leave the check not met until a new outcome arrives. Never re-tier it.
3. **Nothing is claimed unseen.** This skill never runs an evaluation, paid or free, and never says
   a criterion passed or failed without the results in front of it.
4. **Nothing is signed unstated.** A sign-off is recorded only when the person says it happened,
   with who, their role and the date.
5. **The company's rules stay with the company.** Cite the intake case and the rule set version.
   Never copy the questionnaire, the scores or the rules into a document.

---

## Step 1 — Pick the work

If the person named what they want, go to it. Otherwise open with the menu:

> What do you need?
>
> 1. **Read the risk tier**: bring the intake outcome
> 2. **Draft the evaluation**: the blocking criteria for this tier
> 3. **Build the red-team set**: inputs built to make it fail
> 4. **Write the conformance check**: met or not met, and who signs
>
> Or tell me where you are and I'll suggest one.

Every item needs the tier, so item 1 always comes first. If the person starts at 2, 3 or 4 without
an intake outcome, read the tier first.

If they describe their situation instead of picking, route them:

| They say | Route to |
|---|---|
| "What's our risk tier?" or "we haven't done intake" | 1 |
| "We have an eval stub; what has to pass?" | 1, then 2 |
| "Try to break it", "red team", "adversarial" | 1, then 3 |
| "Are we ready for the gate?", "results are in", "Legal signed" | 1, then 4 |
| "The prototype changed since intake" | 1: the change check |
| "Write the eval stub" or "what does good look like?" | `aipos-rapid-validation` |

## Step 2 — Read the reference

| Work | Reference |
|---|---|
| 1 Read the risk tier, and the change check | `references/risk-tier.md` |
| 2 Draft the evaluation, and read back the results | `references/eval-run.md` |
| 3 Build the red-team set | `references/red-team.md` |
| 4 Write the conformance check, and record sign-offs | `references/conformance-check.md` |

Follow the reference's steps and output format. Ask only for what is missing; never ask again for
something the person already gave.

## Step 3 — Save

The evaluation draft and the conformance check have fixed paths in the repository the person
chose for this opportunity, beside the other Validate documents:

```
validation/<opportunity>/eval_criteria.yaml
validation/<opportunity>/conformance.md
```

Offer the save once, and write only what the person authorizes. After writing the conformance
check, run the Validate format check and report what it finds:

```sh
python ../aipos-rapid-validation/scripts/check_validate_artifacts.py validation/<opportunity>/
```

It is at `../aipos-rapid-validation/scripts/check_validate_artifacts.py`, relative to this skill.

## Step 4 — Close the loop

End every piece of work with three lines:

- **The tier:** the intake case, the rule set version, the risk, and whether it still stands.
- **The check:** met or not met, and the first thing that would change that.
- **Next:** the one piece of work that moves the check forward.
