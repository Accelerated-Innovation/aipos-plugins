# Validate phase: stages and activities

The maintainers' catalog of the Validate phase: its four stages, the activities in each, and
the identifier for every one of them. Use it to refer to a piece of the lifecycle exactly, in
issues, plans and reviews.

**This catalog is for maintainers, not for skills.** The identifiers here never appear in a skill,
a skill's references or evals, or anything a skill produces. Skills name the stage or activity
in plain language ("plan the study", "refine in 3 Amigos"), and they never point at each other
by number. A model that is fed numbers treats them as meaningful and carries them into its
output and into code.

The activity wording follows the consolidated AIPOS lifecycle model (December 2026), with the
changes listed under [Where this differs from the lifecycle model](#where-this-differs-from-the-lifecycle-model).

## Structure

| Level | What it is | Example |
|---|---|---|
| **Phase** | One of the five AIPOS phases. Phases are not strictly sequential: work can move back to an earlier phase. | Validate (Phase 3) |
| **Stage** | A group of related work within a phase. Stages are numbered across all phases, so a stage number is unique without its phase. | 09 Plan and prototype |
| **Activity** | A piece of work within a stage. Activities can be done in any order and skipped when the opportunity does not need them. | 09.01 Plan the validation study and set the pass/fail rules |

Older documents call activities "steps" and number them 43 to 60. The *Was* column below maps
those numbers to the new identifiers.

## Identifiers

- A stage is two digits: `09`.
- An activity is its stage, a dot, and two digits: `09.01`.
- A sub-activity, if one is ever needed, adds one more level: `09.01.01`.
- A new activity takes the next free number in its stage. Numbers are never reused or shifted,
  so nothing becomes `47A`, and an identifier never changes once it is published.
- The order of activities in a table is a suggested order, not a sequence. Where the order
  matters, the activity says so.

## Validate (Phase 3)

**Earn the commitment: does it work, and will they pay?**

Validate ends at a **hard gate**: go, revise or no-go. Its output is the **validation decision**.

### 09 Plan and prototype

Plan the validation study, set the pass and fail rules, and build the prototypes.

| ID | Activity | Who | Includes | Skills | Was |
|---|---|---|---|---|---|
| 09.01 | Plan the validation study and set the pass/fail rules before testing | System drafts, user approves | Assumptions, riskiest first · experiment design · pass/fail criteria and decision rules | rapid-validation | 43 |
| 09.02 | Build the prototypes, spikes, test data and pricing test materials | User, with the skill | Moved from the Design phase | rapid-validation, synthetic-data | 44 |
| 09.03 | Set up the study | User, with the skill | Participants · environments, data and instrumentation · schedule and readout | synthetic-data; recruiting and scheduling (planned) | 45 |

An idea that started inside the team, with no problem in the engine yet, enters at 09.01 through
the route in [Validate phase: the entry route for internal ideas](validate-internal-ideas.md).

### 10 Test

Usability, value, willingness to pay, feasibility, AI behavior and conformance. The activities
run in parallel.

| ID | Activity | Who | Includes | Skills | Was |
|---|---|---|---|---|---|
| 10.01 | Test usability and trust with users | User | Moderated and unmoderated tests · AI trust patterns · accessibility · perceived experience | usability-testing (planned) | 46 |
| 10.02 | Test value with customers | User, with the skill | Solution interviews and concept tests · comparative tests · Wizard-of-Oz · segment fit · outcome against baseline | rapid-validation | 47 |
| 10.03 | Test willingness to pay and secure commitments | User, with the skill | Pricing tests · packaging and tiers · LOIs, pre-orders, paid pilots | rapid-validation; pricing-and-business-case (planned) | 48 |
| 10.04 | Test technical feasibility | User, with the skill | Spikes · integrations · performance · data availability and rights · run cost · security and privacy controls | rapid-validation | 49 |
| 10.05 | Evaluate AI behavior and safety | System runs, user reviews | Offline evals · red-teaming · fairness · human-in-the-loop controls · expert evaluation · drift baselines | ai-assurance (planned) | 50 |
| 10.06 | Confirm regulatory and Responsible AI conformance for the risk tier | User, with Legal & Compliance | | ai-assurance (planned) | 51 |

Where the risk tier comes from, and what 10.05 and 10.06 check against it, is in
[Validate phase: AI evaluation and risk-tier conformance](validate-risk-tier-conformance.md).

### 11 Pilot

Agree, run and review a pilot, when the opportunity needs one.

| ID | Activity | Who | Includes | Skills | Was |
|---|---|---|---|---|---|
| 11.01 | Agree the pilot with design partners | User, with Legal & Compliance on the terms | Partner selection · scope, success criteria and terms | rapid-validation | 52 |
| 11.02 | Run the pilot | User; the system tracks | Onboarding and support · usage, outcomes and issues · mid-pilot review | pilot-management (planned) | 53 |
| 11.03 | Review the pilot with partners and decide: extend, proceed or stop | User | | pilot-management (planned) | 54 |

What the agreement at 11.01 holds is in [Validate phase: agreeing the pilot](validate-pilot-agreement.md).

### 12 Define the scope and commit

Draft the behavior, slice it to a validated MVP, complete the Final Build Spec and refresh the
business case, then reach the validation gate.

| ID | Activity | Who | Includes | Skills | Was |
|---|---|---|---|---|---|
| 12.01 | Draft the behavior from the opportunity (starts as test results arrive) | System drafts, with the product manager | Features · Rules and Gherkin scenarios · acceptance evals for AI features | feature-create; ai-assurance for evals (planned) | 55 |
| 12.02 | Refine in 3 Amigos and fold in the validation findings | User (Product, QA, Engineering) | | feature-refine | 56 |
| 12.03 | Update the design, architecture, non-functional and security sections from the validation findings | User (product trio) | Moved from the Design phase | No skill yet | 56a |
| 12.04 | Slice the scope to the validated MVP | System proposes, user confirms | Release slices · journey links and dependency map | feature-slice, workflow-create, map-render | 57 |
| 12.05 | Synthesize the evidence and refresh the business case | System, with the product manager; Finance supports | Results and evidence log · unit economics · viability brief | rapid-validation; pricing-and-business-case (planned) | 58 |
| 12.06 | Assemble the Final Build Spec, the commitment package and the Development handoff | System; Finance checks the business case | Product (features, Rules, scenarios) · design · architecture · security · changes since the Preliminary Build Spec | rapid-validation, design-governance; finance-review (no skill yet) | 59 |
| 12.07 | The decision forum decides at the validation gate; the system records it and hands off | User, then the system; Finance releases the funding | Go, revise or no-go · approves the Final Build Spec · handoff to Development · learning back to Strategy | stage-gate (planned) | 60 |

The forum at 12.07 includes Finance, Marketing, and Legal & Compliance.

The documents stage 12 hands on, and which one owns each section, are mapped in
[Validate phase: the artifacts and who owns each section](validate-artifacts.md).

How the selected feature packages reach the graph as a baseline before the decision at 12.07 is
in [Validate phase: publishing the baseline to the graph](validate-baseline-publish.md).

How the decision at 12.07 is recorded against that baseline is in
[Validate phase: recording the Validation Decision](validate-commitment-record.md).

## Go-to-market during Validate

Three go-to-market activities run alongside Validate: G4 (test messaging, pitch and buying
process), G5 (validate channels, onboarding and support, during the pilot) and G6 (convert
pilots and refresh the launch plan, after the pilot). They belong to the go-to-market track,
which is not yet numbered, and keep their G identifiers until it is.

## Where this differs from the lifecycle model

| Activity | Lifecycle model | Here | Why |
|---|---|---|---|
| 09.01, 09.03 | "validation cycle", "Set up the cycle" | "validation study", "Set up the study" | "Cycle" was ambiguous, so it is now "study". |
| 12.01 | "Decompose the epic and draft the behavior" | "Draft the behavior from the opportunity" | Behavior is drafted from the opportunity. Epic decomposition remains only as a legacy route in feature-create. |
| 12.03 | 56a | 12.03 | The outline gives it a full identifier, so the activities after it move down one place. |

Readiness labels are not repeated here, because they change as skills ship.

## Keeping this catalog current

- When the lifecycle model changes, change this file in the same week, and note any wording
  that differs from the model in the table above.
- Other AIPOS components use the same outline. If two disagree, fix one of them rather than
  keeping a mapping.
- Skills change only their plain-language names when an activity is renamed. A skill never
  needs to change when an identifier does.
