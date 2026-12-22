# Evidence base

**Produces:** the one running record of what validation has found for an opportunity: where
the evidence came from, what the mandate has paid for, every finding, every contradiction and
every claim nobody has checked.

**Path in the spec repo:** `validation/<opportunity>/evidence-base.md` (see
`references/record-writeback.md`, "The spec repo").

It is not one of the seven menu artifacts. It is the ledger they all report into. The other
artifacts each hold a snapshot (the five-line header from `references/evidence-intake.md`);
this document holds the history. The viability brief and the commitment package read from it
and cite its items by number instead of restating them.

## When to open it, and when to update it

- **Open it** the first time an artifact for this opportunity is saved as a file, or when the
  PM asks for it. Fill the header from evidence intake and the mandate from the exploration
  mandate. The problem, decision thread and opportunity ref come from intake's graph
  identifiers; this header is where the rest of the Validate phase reads them from. A PM who wants a single inline artifact and no files does not need one; do not
  insist.
- **Update it** whenever work has actually run: sessions held, a test closed, spike days spent.
  A plan reserves budget; it adds a ledger row, not a finding.
- **Read it first** whenever one exists. Do not ask the PM again for anything it already
  records.
- **It is final** when the viability brief is written. Later evidence starts a new row and,
  if it changes the decision, a new brief.

Offer each update the same way as any other save: once, within the PM's authorization. When
there is no file to write, hand the PM the new rows as text.

## Output template

```markdown
# Evidence base — <opportunity>
**Problem:** <problem identifier copied exactly | unknown>
**Decision thread:** <thread identifier copied exactly | unknown>
**Opportunity ref:** <opportunity identifier copied exactly; for a proposed problem, its problem identifier | unknown>
**Last updated:** <date> · after <artifact or work that ran>

## Evidence base
**Source:** <record and access limits | supplied interview transcripts | PM interview only>
**What's backed:** <...>
**What isn't:** <...>
**Mandate:** <decision ref · owner · agreed budget and units · decision date · horizon | none declared [A]>
Claims below are marked [E] evidence-backed, [I] inferred, [A] assumption.

## Mandate ledger
| Date | Artifact or work | Plans | Used | Budget remaining | Horizon |
|---|---|---|---|---|---|
| | | <n reserved, or —> | <n consumed by work that ran, or —> | <used / declared> | <met / passed by n days> |

## Validation work completed
| Artifact | Done | Result | Budget used | File |
|---|---|---|---|---|
| Interview guide | <date / not run> | <finding, by E number> | <n of the interviews budgeted> | <filename> |
| Problem sizing | | | | |
| Visual prototype | | | | |
| Demand test | | | | |
| Feasibility spike | | | | |
| Eval stub | | | | |
| Pilot | | | | |

## Results and evidence log
| # | Finding | Mark | Source | From |
|---|---|---|---|---|
| E1 | <one finding, in a sentence> | [E] / [I] / [A] | <source identifier and its access limits> | <artifact or session> |

## Contradicting evidence
| # | What is claimed | What contradicts it | Sources |
|---|---|---|---|
| C1 | | | |

## Unverified claims
| # | Claim | Who made it, where | What would check it |
|---|---|---|---|
| U1 | | | |
```

## Rules for the items

- **One finding per `E` row.** A row that holds two findings cannot be cited for one of them.
- **Numbers are permanent.** Add new items at the end. Never renumber, reuse or delete one. A
  finding that later evidence overturns stays, marked `superseded by E7`, so anything that cited
  it can still be traced.
- **Other documents cite, they do not copy.** The viability brief writes "evidence base E3, E5",
  never the finding again. A paraphrase is a second copy that drifts from the first.
- **A contradiction stays a contradiction.** Record both sides and their sources. Do not resolve
  it, weigh it or drop it here; whether the evidence is adequate is the accountable person's call.
- **An unverified claim is not a finding.** A remark in a readout or an estimate nobody measured
  goes under unverified claims, attributed, until something checks it. When it is checked, add the
  result as a new `E` row and note it beside the `U` row.
- **Marks and sources travel with the value.** Each `E` row keeps its provenance mark and its source
  identifier, as `references/evidence-intake.md` requires. Simulated or rehearsal results say so in
  the finding.

## What does not belong here

- **Gaps in the evidence and risks accepted by deciding.** They belong in the viability brief's
  gap and risk log, which cites `E` numbers.
- **Open questions about the behavior being committed.** They belong in the commitment package's
  unresolved register.
- **The recommendation.** The evidence base says what is known. The viability brief says what to
  do about it.
