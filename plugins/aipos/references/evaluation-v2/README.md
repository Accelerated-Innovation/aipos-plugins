# Review an evaluation handoff

This directory pins GovKit's backend schema and offline validator with fixture revision `evaluation-v2.1`. The manifest records every example's SHA-256 digest, expected identities and measurements. The schema, validator and examples come from the [GovKit repository](https://github.com/Accelerated-Innovation/governed-ai-delivery) under the [Apache License](LICENSE). Verify all digests in the deterministic test job when refreshing the pin.

Use version 2 for an agreed handoff to compatible backend or CLI readers. Confirm support before switching a team's default. Keep existing packages in their current format until the owners review a change. UI and data projects keep their own contracts. Product can draft and refine without installing GovKit.

## Draft and refine

1. Start with the stated behavior. Choose `mode: deterministic` for ordinary tests or `mode: llm` when the feature uses a model. Record the team's answer to the multi-agent question. Leave unknowns out of the draft. Put each unresolved decision and its owner in `open_questions`. See [draft.yaml](draft.yaml).
2. Use one top-level `criteria` list. Keep a stable `name` per expectation and preserve the product `id`, `rule_link` and applicable `scenario_link`. The graph uses `<package>#evaluation:<name>`. Do not mirror a list or use YAML aliases.
3. Use `kind` to distinguish a deterministic assertion from a probabilistic score. Record the method, data source, target, evidence and owner. Record `gate` (blocking or advisory) independently of `execution_class` (free, paid or human). Establish sample size, dataset revision and scorer for a distribution. A passing score cannot excuse a forbidden state change. See the [deterministic](deterministic.yaml), [probabilistic](probabilistic.yaml) and [mixed](mixed.yaml) examples.
4. Confirm the engineering quality settings and resolve open issues before removing `open_questions` and setting `status: ready`. Use the reviewed package bytes for handoff. A missing target blocks readiness. A missing required result leaves verification open. A failing blocking result fails verification. Show advisory results separately. Never infer approval or run paid evaluations.

## Check offline

Use Python with the dependencies in [requirements.txt](requirements.txt). From this directory run the appropriate check against the feature file.

```sh
python validate.py --allow-draft /path/to/eval_criteria.yaml
python validate.py /path/to/eval_criteria.yaml
```

The first command permits owned gaps. The second checks readiness for execution. Neither authorizes development or proves execution. If the validator is unavailable, report the unchecked handoff.

## Review a legacy conversion

Read `evaluation_criteria` and its old `llm_evaluation.criteria` alias once. If independent lists disagree, ask the owner. Review a separate proposed file and preserve the original. Keep any indexed name. Ask for a stable name when only an ID exists. Carry forward every link, evidence requirement, tool and owner. Escalate any setting without a lossless mapping.

For example, an owner who confirms that E2 measures a groundedness ratio of at least 0.95 can approve `target: {metric: groundedness, comparator: ">=", value: 0.95, unit: ratio}`. The same number in percent has a different meaning. A requirement of `< 3s` excludes exactly three seconds. Strict inequalities are unsupported. Keep the literal requirement in an owned draft question and block handoff. Never substitute `<=`. Re-review the diff and obtain fresh approval before changing the baseline.
