# Setup Blueprint — Handover

The same package in the format aipos-feature-create writes after AI-959: the register as
one bullet per item, and an empty section as a prose line under its heading.

| | |
|---|---|
| **Key** | FEATURE-bullet_format |
| **Source** | none |
| **Status** | Draft 0 — not yet refined |

## Functional scope

- When a Blueprint is completed, produces a discovery-session brief for the facilitation team.

## Out of scope

Nothing excluded yet.

## Produces

- discovery-session-brief
- connector-request

## Consumes

No artifacts consumed.

## Open questions and gaps

- **U1 · Blocking** — Where does the brief go — the portal, email, or the engine? Why: changes where contact data travels. Settled by: decision from Jason / Marty.
- **U2 · Not blocking** — Skip a request for a source that is already connected? Why: needs an engine status read. Settled by: engine ingestion-status read.
