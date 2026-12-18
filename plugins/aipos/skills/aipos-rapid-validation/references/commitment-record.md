# Recording the commitment

**Use when:** the accountable person has decided **GO** at the validation gate and wants the
decision recorded against the commitment package. The package is **ready for commitment**: its
baseline is published and read back, and nothing blocking is left in its register.
A NO-GO or REVISE is not recorded this way: see section 9.

**Produces:** a commitment in the Product Definition Graph, approved by the person who is signed
in, binding the package's repositories, baseline tags, commits and selected identifiers.

**Does not produce:** a decision. The person decides; this flow carries their decision to the
engine, in their own session, after they have seen exactly what will be recorded. It never
records a decision on anyone else's behalf, and an approval is not yet permission to build: that
is a separate answer the engine gives per repository.

## 1. Who approves

**The approver is the person signed in.** The engine records whoever's credentials make the call,
and takes no other name. Never pass an identity argument (`decided_by`, `declared_decided_by`,
`prepared_by` or any other), even when the person names someone: the engine refuses it, and a
caller who could name an approver could approve as anyone.

So when the person says someone else made the call (a VP in the forum, a product lead who is
away), that person records it in their own session. Say so, and offer the preview for them to
use. Do not record it from this session as if it were theirs.

**Do not check roles.** Do not ask whether the person is a PM, and do not decide from their title
whether they may approve. The engine decides, and a refusal says so (section 5).

## 2. Build the call

`approve_commitment` takes:

| Argument | Value |
|---|---|
| `problem_id`, `thread_id`, `opportunity_ref` | The package's three identifiers, copied exactly from its header |
| `baseline_digest` | GovKit's digest of the contract below: `sha256:` and 64 lowercase hex characters |
| `bindings` | One per repository, from the package's Bindings: `repository`, `baseline_tag`, `commit` (the full 40 characters) and `requirements` (the selected scenario and criterion identifiers) |
| `rationale` | The person's reasons, in their words. Draft it from the viability brief's recommendation and let them edit it before the preview |
| `consequence_class` | `standard`, unless the person says `high` |
| `idempotency_key` | A key that names this decision, such as `<opportunity>/<baseline tag>/approve`, at most 128 characters |

Every value comes from the package or from the person. **A missing value stops the call.** Name
what is missing and where it would come from; never fill one in, guess one or leave it out to get
the call through. A package that is not ready for commitment is not recorded.

### The contract the approval binds

The approval binds a **contract**: `commitments/<key>/contract.json` in the repository, in
GovKit's behavior-contract format (version 1). It is what Development's gates check the code
against, and its digest is what the engine records. Write it from the package; it restates
nothing and approves nothing.

| Contract field | From |
|---|---|
| `version` | `1` |
| `commitment_key` | The opportunity slug, as in `validation/<opportunity>/`. A replacement has its own key (section 7) |
| `opportunity` | `opportunity_ref` and `decision_thread_ref`, the package's identifiers; `outcome`, the problem's outcome as the graph holds it (`get_problem`, or the Intent proposed for an internal idea), word for word; when it cannot be read, ask the person for it and say it is theirs |
| `sources` | One per repository: `source_key`, the repository's name without its owner (`billing-app`); `repository`, as in the package; `revision`, the bound commit; `path`, `features`; `kind`, `repository` |
| `selected_behavior` | Every selected Rule and scenario: `ref` as `<source_key>/<package identifier>` (`billing-app/receipt-export#scenario:own-account-export`), its `kind`, `id_source` `tag`, and its `content_digest` |
| `exclusions` | The package's excluded Rules and scenarios, each with its reason, in the same reference form. Behavior excluded only by name (a prototype's) has no identifier: it stays in the package and is never given one |
| `evidence` | Evidence-base items that carry a graph identifier, with `role` `supporting` or `contradicting`. One without a graph identifier stays out, and is never given one |
| `unresolved_questions` | The register's items, each with `blocks_commitment`. A ready package has none blocking |

Never write an approval, an approver, a status or a commitment id into the contract.

**The digests are GovKit's.** Each selected entry's `content_digest` covers the element with
everything it depends on (its steps, Examples, Background and Rule), and `baseline_digest` is
taken over the whole contract in GovKit's canonical form. Produce both with GovKit, from the
repository at the bound commit. Never compute, estimate or copy one by hand: a digest nobody else
can reproduce binds nothing. When GovKit cannot produce them here, say the contract is not sealed,
and do not call `approve_commitment`.

A selected Rule or scenario without its own `@rule:` or `@scenario:` tag has only an identifier
derived from its title, which changes when the title does. It cannot go in a contract; the
package is not ready for commitment until the feature package tags it.

**The contract goes into the repository with its id.** GovKit's gate reads every folder under
`commitments/` and reports a contract with no `commitment.json` beside it as not authorized. Keep
the contract out of the main branch until the approval is recorded, then save both together
(section 4).

## 3. Preview, then write only on a yes

1. **Preview.** Call `approve_commitment` with `dry_run` set and the idempotency key. It is
   checked exactly as the write would be, and nothing is recorded. Show the person the record as
   it would be stored: the three identifiers, each binding in full (repository, tag, commit, every
   selected identifier), the rationale and the class, and anything the engine refused.
2. **Ask once.** "Record this commitment?" The write needs an explicit yes **to this preview**. A
   yes given before the preview existed, approval of the package's content, or "just do it" is
   not that yes. If anything in the preview changes, preview again and ask again.
3. **Write.** Call again without `dry_run`, with the **same** idempotency key. If the call fails or
   times out, retry with the same key: the engine returns what it recorded and writes nothing
   twice. A new decision (a different binding, a later baseline) takes a new key.
4. **Report what came back,** exactly as returned: the commitment id the engine assigned, and
   that the approval is recorded. A dry run records nothing and returns no commitment; never
   report a preview as recorded.

## 4. Read it back, and keep the id

**Approved is not ready to build.** A recorded approval authorizes work in a repository only once
that repository's baseline is indexed at the bound commit and holds every selected identifier.
So after every approval or replacement, read `get_commitment` with the id the engine returned,
and report what it says, for each repository it binds:

| It says | Report |
|---|---|
| `authorizes_work` true, with `since` | Work in that repository is authorized, since that time |
| `COMMITMENT_INCOMPLETE`, with `missing` | Not authorized yet: the baseline is not indexed, or lacks the identifiers listed. Name each one |
| `COMMITMENT_BASELINE_MISMATCH` | Not authorized: the tag is indexed at another commit than the one bound. The binding has to be corrected by a replacement |
| `COMMITMENT_INVALIDATED` or `COMMITMENT_SUPERSEDED` (as the whole commitment's reason) | It no longer authorizes anything; for a replaced one, read its successor |

The commitment authorizes work as a whole only when every repository does. Never say "approved,
ready to build" from the approval alone, never tell Development they are cleared while any
repository is not authorized, and never round a partial answer up. When `get_commitment` cannot be
read, say the approval is recorded and whether it authorizes work is not known yet.

**Keep the id where the gates look for it.** The engine assigns the commitment id; nothing else
names the commitment, and looking it up by anything else finds nothing, which reads as not
authorized. Write it, after the person's yes to saving, to:

```
commitments/<opportunity>/commitment.json      {"commitment_id": "<the id, exactly as returned>"}
```

in the repository the Validate documents live in, beside the contract the approval binds, with
`<opportunity>` the same slug as in `validation/<opportunity>/` and the baseline tags. Never put
the id inside the contract: the contract is digested, and the approval binds that digest. A
replacement has its own key, so its contract and id go in a folder of their own (section 7). When
the bindings name other repositories as well,
say that each of their gates needs the same file, and write to a repository only with the person's
yes for that repository.

## 5. When the engine refuses

Every refusal records nothing. Say that, say what the code means, and say what would resolve it.
Do not retry with altered arguments to get past a refusal, and do not mark the package approved
"for now".

| Code | What it means | What resolves it |
|---|---|---|
| `APPROVAL_NOT_AUTHORIZED` | The person signed in holds neither the `pm` nor the `discovery_lead` role. An administrator is refused too, by design | A person with product approval authority records it in their own session |
| `VALIDATION_ERROR` | An argument is malformed, or an identity was passed | Fix the argument from the package; never pass an identity |
| `REQUIREMENTS_REPOSITORY_UNKNOWN` | A binding names a repository the engine has not registered | The graph operator registers it; then publish and bind again |
| `COMMITMENT_BINDING_INVALID` | A bound baseline is already indexed and is not what was bound: another commit, or selected identifiers it does not hold. The details say which | Read the baseline back and correct the binding in the package |
| `BASELINE_MISMATCH` | The bindings are malformed: a repository twice, or an identifier twice | Correct the package's Bindings |
| `PAYLOAD_TOO_LARGE` | More than 50 repositories or 5,000 identifiers | Narrow the selection; that is a scoping decision for the person |
| `COMMITMENT_NOT_FOUND` | The commitment named does not exist | Check the id against `commitments/<opportunity>/commitment.json` |
| `CONCURRENT_DECISION` | The commitment already has a successor | Read the current one; decide from there |
| `IDEMPOTENCY_KEY_CONFLICT` | The key already records a different decision, or another person's | Use a new key for a new decision |
| `WRITE_RECORD_UNAVAILABLE` | The engine could not write the record | Retry with the same key |

## 6. Without the commitment tools

The tools may be missing: no graph is connected, or the connected engine does not offer
`approve_commitment`. Then the decision cannot be recorded from here. Say exactly that, keep the
package **prepared**, and do not tell anyone they are cleared. Offer the decision written up for
the approver to record once the tools are available, marked plainly as **not recorded**. Never
show a simulated write, an invented commitment id or a status the engine did not return.

The same holds when the person declines the preview: nothing is recorded, and the package stays
as it was.

## 7. Moving to a newer baseline

A recorded commitment stays bound to its baseline. A later tag changes nothing until a person
replaces the commitment, so when a selected scenario is edited after the bound commit, the work
is: tag the new commit with the next number, read it back, bind the new tag and commit in the
package, then **replace** the commitment. Never approve a second commitment beside the first,
and never replace one because the package went stale: offer it, and the person decides.

`replace_commitment` takes the id of the commitment being replaced (`commitment_id`, from its
`commitment.json`) and then every argument of an approval, built as in section 2 from the updated
package. The successor is checked as any approval is, and needs the same authority.

A contract's key is never reused, so the successor gets a contract of its own, under
`commitments/<opportunity>-<n>/`, where `<n>` is the number of the baseline tag it binds
(`receipt-export-2` for `baseline/receipt-export/2`), with its own digest. Leave the replaced
commitment's folder as it is unless the person decides otherwise.

Preview and write exactly as in section 3, with a new key for this decision, such as
`<opportunity>/<new baseline tag>/replace`. The preview shows what changes: the old and new tag
and commit for each repository, and any identifier added to or dropped from the selection. The
result names the **successor**, the new approval; the replaced commitment stays readable and no
longer authorizes anything. Report the successor's id as the commitment from now on.

## 8. Withdrawing a commitment

When the accountable person decides a recorded commitment should no longer authorize work, and
nothing replaces it, `invalidate_commitment` withdraws it. It takes the `commitment_id`, a
`reason` in the person's words, and a key such as `<opportunity>/<commitment id>/withdraw`.

Preview and write as in section 3. Say plainly what follows: the commitment authorizes nothing
from now on, in any repository, and stays on the record as approved and then withdrawn. To bind
something else instead, it is a replacement (section 7), not a withdrawal and a new approval.

A commitment already replaced cannot be replaced or withdrawn again (`CONCURRENT_DECISION`): read
its successor and decide from there.

## 9. A NO-GO or REVISE

There is no commitment to make, and today the graph has no way to record either decision. So
nothing is written to the graph, and none of the tools above is called: a commitment tool records
a GO, never a stop. Write the decision up instead, in the viability brief's "If NO-GO or REVISE"
section:

- **NO-GO:** the assumption that failed, with the evidence that disproved it.
- **REVISE:** what must change, each with the evidence that calls for it, and where the work goes
  back to: the problem, the solution or feasibility, with the next artifact.

Say plainly that the decision is **not recorded in the graph**, and hand it to the person to keep
with the opportunity. Never describe it as recorded, logged or closed in the graph. When the graph
gains a way to record these decisions, it is recorded there like a GO: previewed, and written on
the accountable person's yes.
