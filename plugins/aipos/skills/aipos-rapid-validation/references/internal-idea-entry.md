# Internal idea entry

**Use when:** the idea started inside the team and has no problem in the Product Definition Graph
yet: no problem identifier, no decision thread. Such an idea never came through signal intake and
clustering, so nothing in the graph points to it. Without a problem and its thread, the decision
at the validation gate cannot be recorded against anything, however good the evidence.

**Produces:** a problem in the **Proposed** state with its own decision thread, or the idea's
Intent attached to a problem the graph already holds. Either way, the problem identifier and
thread identifier the engine returns, copied exactly.

**Does not produce:** an approval of any kind. Proposing an idea does not approve it, rank it or
start an exploration. Approving exploration, with its budget and horizon, is the discovery lead's
decision, made separately. Never make that call in this flow, even when the person asks for both
in one breath: propose, then say that exploration approval is the discovery lead's to record.

## 1. Check that it is really new

If the person already has a problem identifier for this idea, use it; there is nothing to propose.
Read the problem if a connector can, and carry its identifiers into the intake.

Otherwise, before proposing anything, run `find_similar_problems` with the idea's outcome and
statement. Show what comes back:

| Result | What to offer |
|---|---|
| A **strong** match | Attach the idea's Intent to that problem (`attach_intent`) instead of proposing a duplicate. Name the match and why it looks like the same problem. |
| A **possible** match | Show it and ask whether it is the same problem. The person decides; do not decide for them. |
| A match flagged **archived** | Offer to propose again in its place (`propose_problem` with `reproposes` set to that problem), so the history stays joined. |
| An empty list | No near-duplicate is held. Proceed to propose. |
| The call fails | **The check did not run.** An unavailable index is not an empty result. Say so, and do not tell the person there are no duplicates. They may wait and retry, or propose anyway knowing the check was skipped; say that choice on the record. |

Matches come with a band, never a score. Do not invent one or rank matches beyond the order given.

## 2. Draft the Intent

Both `propose_problem` and `attach_intent` take the same five fields, all required:

| Field | What it holds |
|---|---|
| Outcome | The change in the world the idea is for, stated as the user's problem, not the solution |
| Why it matters | Why that outcome matters now |
| Affected parties | Roles or segments, never named people |
| Evidence needed | What would show the problem is real and worth solving |
| Decision informed | What the team will decide once that evidence is in |

Draft them from what the person has said and show them back; ask only for what is missing. Keep
every field at the level of roles, teams and segments: the engine refuses a person-level value
(a name, an email address, a phone number) in any field. Mark what the person has not checked as
an assumption, as every artifact in this skill does; proposing does not turn a hunch into evidence.

## 3. Preview, then write only on a yes

1. **Preview.** Call the tool with `dry_run` set. It validates exactly as the write would and
   records nothing. Show the person the fields, the team it will be recorded for, and anything the
   engine refused.
2. **Ask once.** "Record this proposal?" or "Attach this to <problem>?" The write needs an
   explicit yes to that preview. Approval of the drafted text is not approval to write.
3. **Write.** Call the tool again without `dry_run`, with an idempotency key that names this idea.
   If the call fails or times out, retry with the **same** key: a retry with the same key never
   records twice.
4. **Report what came back.** The problem identifier and thread identifier exactly as returned:
   no prefix added, no namespace normalized. A dry run returns blank identifiers; never report
   those as recorded.

When the person holds several teams and nothing fixes one, the engine asks for a team. Ask the
person which; never pick one.

## 4. When the engine refuses

Report the refusal as the engine gave it and what would resolve it. Do not work around it, and do
not retry with altered fields to get past it.

| Code | What it means |
|---|---|
| `TEAM_REQUIRED` | The person holds several teams; ask which one the idea is for |
| `TEAM_NOT_HELD` | The named team is not one the person holds |
| `PROBLEM_NOT_FOUND` | The problem to attach to, or to propose again in place of, is not held |
| `PROPOSAL_NOT_ARCHIVED` | Proposing again in place of a problem works only for an archived proposal |

## 5. Without a connected engine

When no Product Definition Graph connector is available, or the person declines the write,
nothing is recorded. Give the five Intent fields ready for the person to propose through the
engine's own interface, and say plainly that nothing was recorded and the problem and thread
identifiers stay unknown until someone does. Never show a simulated write or invented
identifiers.

## 6. What the proposal is, and what comes next

Tell the person, once, what they now have:

- The problem is **Proposed**, not approved. It sits outside the ranked opportunity list for now.
- It expires at the end of the team's expiry window unless the discovery lead approves an
  exploration on it. An idea nobody backs rolls off; that is intended.
- Evidence gathered in validation is what earns its place. The study starts from here.

Then carry the problem identifier and thread identifier into the intake (`references/evidence-intake.md`),
and continue with the artifact the person chose.
