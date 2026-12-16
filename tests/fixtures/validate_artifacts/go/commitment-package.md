# Commitment package — setup-blueprint
**State:** prepared — not approved
**Commitment readiness:** not ready for commitment — 2 blocking items in the unresolved register

## Bindings
**Problem:** PRB-31
**Decision thread:** DT-31
**Opportunity ref:** OPP-31
**Evidence:** evidence-base.md
**Source key:** aipos-dryrun
**Immutable source revision:** c5629e856ecd00d26c0efdb353f9ccea1d4d9ac7

## Selected Rules
- aipos-dryrun/FEATURE-AIPOS-BP-capture#rule:blueprint-minimum
- aipos-dryrun/FEATURE-AIPOS-BP-capture#rule:owner-per-source

## Selected scenarios
- aipos-dryrun/FEATURE-AIPOS-BP-capture#scenario:complete-blueprint
- aipos-dryrun/FEATURE-AIPOS-BP-handover#scenario:brief-lists-choices

## Exclusions and reasons
| Excluded | Reason |
|---|---|
| aipos-dryrun/FEATURE-AIPOS-BP-capture#rule:save-and-resume | Tagged for a later release; most completed in one sitting |
| Configuring the engine | No endpoint exists to receive it |

## Unresolved register
| # | Open question | Blocking? | Why | What would settle it |
|---|---|---|---|---|
| Q1 | How long are source owners' contact details kept? (FEATURE-AIPOS-BP-capture U1) | Blocking | A selected scenario cannot be verified without it | The retention policy |
| Q2 | Where is the brief delivered? | Blocking | Changes the observable outcome of brief-lists-choices | A product decision |

## Evidence that bears on the selection
**Contradicting evidence:** C1
**Unverified claims:** U1

## Authority and next action
This package is prepared. Submitting it would make it awaiting decision; it becomes approved
only when an accountable person records a decision binding this exact revision and selection.

**What this package retires:** the scope-and-handoff gap only.
