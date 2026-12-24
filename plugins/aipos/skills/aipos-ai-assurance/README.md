# aipos-ai-assurance

A Claude skill that checks an AI product against its **risk tier** before the validation gate,
in the AIPOS Validate phase.

Its output is one answer, **met** or **not met**, with the evidence behind it. The decision at the
gate belongs to people.

## Where the tier comes from

From the company's **use case intake**. The intake's outcome gives the risk (Low, Medium or High),
materiality, the evidence required and the specialists who must look at the use case. This skill
reads that outcome. It never works out a tier, and it never copies the company's rules.

## The work

| | Work | What it gives |
|---|---|---|
| 1 | Read the risk tier | The tier block, or a plain "not met: no risk tier" |
| 2 | Draft the evaluation | Blocking criteria that follow the tier |
| 3 | Build the red-team set | Inputs built to make it fail, grouped by the high exposure areas |
| 4 | Write the conformance check | Met or not met, and who signs |

## Layout

```
aipos-ai-assurance/
├── SKILL.md              entry point: menu, routing, the rules that hold everywhere
├── references/
│   ├── risk-tier.md      1, and the check for a product that changed since intake
│   ├── eval-run.md       2, the evaluation draft and reading back the results
│   ├── red-team.md       3
│   └── conformance-check.md  4, met or not met, and who signs
└── evals/
    ├── evals.json        model-graded cases
    └── files/            synthetic intake outcomes, an eval stub and results
```

`SKILL.md` is read first. Each reference has its own steps, output format and quality bar.
