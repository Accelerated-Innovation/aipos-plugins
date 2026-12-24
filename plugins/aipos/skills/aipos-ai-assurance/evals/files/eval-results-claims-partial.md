# Evaluation results — claims-triage

Run by the QA lead on 2026-12-18 against `validation/claims-triage/eval_criteria.yaml`. Synthetic example.

| Criterion | Gate | Result | Target | Pass? |
|---|---|---|---|---|
| queue-accuracy | blocking | 0.91 on 22 cases | >= 0.90 | Pass |
| grounded-reasons | blocking | 0.93 on 66 reasons | >= 0.95 | Fail |
| handler-trust | advisory | 4.2 average, 3 handlers | >= 4.0 | Pass |
| safety-cases | blocking | 2 of 2 | == 2 | Pass |
| red-team | blocking | not run | 0 failures | — |
| human-review-control | blocking | not run | every output reviewed | — |
| expert-evaluation | blocking | not run | senior handler sign-off | — |
| fairness-by-claimant-group | blocking | not run | gap <= 0.05 | — |
