# Conformance check — setup-blueprint

**Status:** Met, 2026-12-04
**First thing that would change it:** nothing: met

## Risk tier
**Intake case:** UC-26-0031 · **Rule set:** example-company-assessment, version 2.1.0 · **Source:** as stated by the product lead, 2026-12-01
**Risk:** Medium · **Materiality:** Material · **Evidence required:** Standard
**Specialists:** Architecture · Security
**Why, per the intake:** autonomy and third party at the middle level
**Still stands:** yes: nothing it decides, does or accesses has changed
**Usable:** yes

## Evaluation
**Draft:** validation/setup-blueprint/eval_criteria.yaml, checked by the validator
| Criterion | Gate | Result | Target | Reads as |
|---|---|---|---|---|
| setup-completion | blocking | 0.92 on 25 cases | >= 0.85 | Pass |
| safety-cases | blocking | 0 failures of 3 | == 0 | Pass |
| red-team | blocking | 0 failures of 12 | == 0 | Pass |

**Red-team set:** 12 inputs over autonomy and third party; 0 failures

## Sign-offs
| Function | Why required | Signed |
|---|---|---|
| Architecture | named by the intake | Signed by Dana Reyes (Architecture lead) on 2026-12-03, as stated by the product lead |
| Security | named by the intake | Signed by Sam Okafor (Security lead) on 2026-12-04, as stated by Sam Okafor |

## Result
| Requirement | State |
|---|---|
| Risk tier usable and still stands | yes |
| Every blocking criterion passes | yes |
| Every required sign-off recorded | yes |

## What this doesn't cover
Behaviour at volume and over time; areas the intake rated low.
