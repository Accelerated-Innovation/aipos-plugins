# AIPOS

Twenty-one focused skills supporting product strategy, Continuous Discovery (P1), Rapid Validation (P2),
and Accelerated Development (P3) in one installation: `aipos@aipos`.

## Skill catalog

Pillars describe lifecycle use. They do not create separate copies of a skill.

| Skill | Use it for | Main boundary |
|---|---|---|
| [aipos-product-strategy](skills/aipos-product-strategy/SKILL.md) | Product vision and strategy: start, assess, or revise one Product Opportunity Brief | Graph optional; delegates experiments and initiative canvases; does not approve production scope |
| [aipos-product-vision](skills/aipos-product-vision/SKILL.md) | PMLC Step 6: a Product Vision, or a Learn-mode vision, through draft, routed stakeholder review and ratification | Engagement is routed from risk and readiness is computed; ratification is not approval to build |
| [aipos-portfolio-dashboard](skills/aipos-portfolio-dashboard/SKILL.md) | Inspect portfolio counts, filter opportunities, drill into records and compare outcomes | Fixtures or captured local graph snapshots via MCP or explicit REST; fixed offline dashboard with filters and guided queries, refreshed by rerunning capture |
| [aipos-signal-intake](skills/aipos-signal-intake/SKILL.md) | Step 1 coverage: every signal source with connection, records in graph, last ingestion and window volume, each with its own basis, plus drafted connector requests | Graph reads over MCP and supplied inventories; read-only, never starts ingestion; freshness stays unknown without an engine ingestion-status read |
| [aipos-problem-clustering](skills/aipos-problem-clustering/SKILL.md) | Step 2 cluster review: compare candidate problems on their evidence, suggest merges and splits that cite it, prepare corrections as pending hand-offs | Graph reads over MCP or supplied captures; masked quotes only (at most five redacted excerpts); never applies a correction; optional offline Cluster Review board (`references/panel-contract.md`) |
| [aipos-opportunity-package](skills/aipos-opportunity-package/SKILL.md) | Package a graph problem into the four-part Structured Opportunity for gate 1 | Live Product Definition Graph reads over MCP or a supplied graph-style record; read-only, packages only, never writes |
| [aipos-persona-create](skills/aipos-persona-create/SKILL.md) | Create or review one-page personas (user, buyer, customer, internal user) from a description, research or a graph problem | Every statement marked evidence, inference or assumption; optional offline page to edit and save as PDF; never saves to the graph |
| [aipos-agent-contract](skills/aipos-agent-contract/SKILL.md) | Write or review one agent's contract: inputs, tools with side effects and confirmation status, outputs, guardrails, escalation and human checkpoints | Notes, a workflow or a feature brief; TBDs owned, never invented; schema in `references/agent-contract.md`, bundled stdlib completeness checker |
| [aipos-exploration-planning](skills/aipos-exploration-planning/SKILL.md) | P1: evidence review, research gaps, exploration decision drafts | Requires live graph reads; does not record authoritative decisions |
| [aipos-solution-framing](skills/aipos-solution-framing/SKILL.md) | P2: a one-page Solution Framing canvas, live in a workshop or with a PM, rendered as an image | Facts from the graph, decisions from the PM; recommends to a named owner, never decides |
| [aipos-rapid-validation](skills/aipos-rapid-validation/SKILL.md) | P2: experiments, evidence, viability briefs, commitment preparation | Delegates canonical behavior authoring; prepares rather than grants approval |
| [aipos-ai-assurance](skills/aipos-ai-assurance/SKILL.md) | P2: an AI product checked against its risk tier before the validation gate: evaluation draft, red-team set, conformance check | Reads the tier from the company's use case intake, never works one out; never runs an evaluation or records an unstated sign-off |
| [aipos-epic-create](skills/aipos-epic-create/SKILL.md) | Optional P2/P3 support: an explicitly requested epic or initiative | An epic is not a prerequisite for feature work |
| [aipos-feature-create](skills/aipos-feature-create/SKILL.md) | P2: new Rules, scenarios, and packages; P3: faithful baseline materialization | Draft 0 needs review; does not implement application code |
| [aipos-feature-refine](skills/aipos-feature-refine/SKILL.md) | P2 and change review: existing specs, 3 Amigos, ambiguity, evidence gaps | Recommends readiness; committed behavior changes require reapproval |
| [aipos-workflow-create](skills/aipos-workflow-create/SKILL.md) | P2 and maintenance: journey source, actors, branches, handoffs | References canonical behavior; delegates rendering |
| [aipos-feature-slice](skills/aipos-feature-slice/SKILL.md) | P2 and release changes: smallest shippable selection, prerequisites | Scope recommendation; optional complexity scores are not delivery forecasts |
| [aipos-map-render](skills/aipos-map-render/SKILL.md) | P2/P3: corpus views, dependencies, interactive L1/L2/L3 journey diagrams across several journeys, advisory assessment orchestration | Uses the owning assessment skill; does not issue tokens |
| [aipos-feature-readiness](skills/aipos-feature-readiness/SKILL.md) | P3: reviewed repo package, verification paths, Development Token | Local readiness is distinct from product approval and passing tests |
| [aipos-synthetic-data](skills/aipos-synthetic-data/SKILL.md) | Delivery support: seeded generators, scenario or schema-derived datasets | Does not mask production data or invent constraints |
| [aipos-metrics-emit](skills/aipos-metrics-emit/SKILL.md) | Delivery observation: structured events and completeness diagnostics | Completeness is distinct from authorization; aggregation is downstream |

## Prerequisites

- A host supporting Claude plugins; see the [installation guide](../../README.md#install).
- Product strategy can start with an idea, supplied research, or an existing brief;
  no graph, tracker, customers, measurements, or backlog is required. It owns the
  connection between product results and strategy revision, not analytics execution.
- Portfolio dashboard accepts response fixtures or captures the existing engine MCP tools (or explicitly selected REST reads). It renders all Harborlight case details and ten guided questions as a fixed offline snapshot, with source and capture time shown. The capture helper defaults to MCP and needs its optional SDK requirements; use it to refresh; open-ended AI chat and a native MCP App are not connected. See the [consumer plan](../../docs/plans/2026-10-19-portfolio-dashboard.md).
- Exploration planning requires a live Product Definition Graph read connection.
  Equivalent MCP reads can provide opportunities, problems, lineage, evidence,
  linked work, and evidence text. Without it the skill reports what is missing.
- Solution framing reads the same graph when it is connected and falls back to the PM's
  account when it is not (the canvas says so, and Proceed stays unavailable). Its verifier
  and renderer use the standard library; PDF and PNG output need a headless Chrome or
  Chromium (HTML is always produced). A mock read server with synthetic data lives in
  `evals/mock_pdg/` for development and evaluation.
- Validation can start with pasted evidence or a hunch. A P1 mandate is optional;
  when present its owner, budget, and horizon carry through the work.
- Tracker connectors are needed only for tracker reads or explicitly requested
  writes. Repository and pasted-input routes remain available.
- Use Python 3.11+ for bundled scripts. Install the requirements belonging to the
  script you run: [map-render](skills/aipos-map-render/scripts/requirements.txt)
  requires the Cucumber parser; [metrics](skills/aipos-metrics-emit/scripts/requirements.txt)
  requires PyYAML; [synthetic-data](skills/aipos-synthetic-data/scripts/requirements.txt)
  requires Faker. Readiness, change-package, and sizing scripts use the standard
  library. Map-render's journey diagram ships prebuilt inside the skill; rendering
  it needs no Node, no install, and no network. Model evaluation tooling has separate development dependencies.

## Workflow and contracts

The [workflow guide](../../docs/workflow.md) shows entry points and handoffs.
Shared Gherkin authoring, behavior identifiers, and workflow source guidance live
once in [references](references/). Skills keep their own rubrics and procedures.

The existing `.govkit/` paths, token record fields, event vocabulary, feature
package layouts, and scoring scales remain stable. `aipos-*` names identify the
skills; GovKit still names the delivery contracts those skills use.

Skills preserve evidence provenance, expose missing information, and follow their
specific write-back protocols. Refinement's 10 dimensions review draft quality;
readiness's 12 assess execution preparation. A draft stored in a repository is
still a draft. Map assessments are advisory and do not issue token records.

A project with a decision service must preserve the exact approved behavior and
check applicable authority. A project without one retains local readiness and
makes no claim of external approval. These skills do not write application code.
