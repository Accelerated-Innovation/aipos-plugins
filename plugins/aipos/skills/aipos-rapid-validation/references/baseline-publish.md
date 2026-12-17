# The repository and its baseline

**Produces:** nothing on its own. It says which repository the Validate documents and feature
packages go to, and what that repository needs before a commitment package can bind a baseline
in it.

## Which repository

Ask once per opportunity, before the first write, and keep the answer for the opportunity's whole
life. The commitment package's **Repository** line names it.

1. **The default is the repository that will build the product,** when it exists and has
   GovKit installed. Features, validation documents and code are versioned together there, so
   what was validated and what gets built are the same files.
2. **Otherwise, a spec repository of its own,** named after the opportunity. That is fine for now:
   the team that builds it can merge it into the build repository later.

Ask, propose the default, and let the person choose. Name the repository as the graph knows it:
`owner/name`, in lowercase. Never pick a repository for them, and never create one without their
yes. If they have not decided, keep writing locally and say that nothing is in a repository yet.

## What the repository needs to publish a baseline

A baseline is published by the repository's own pipeline when a person pushes a baseline tag.
These are one-time steps for whoever administers the repository and the graph; this skill does
none of them, and it never sees a secret.

| Need | Who | How |
|---|---|---|
| The baseline pipeline | Repository admin | Copy GovKit's `ci/github/baseline.yml` to `.github/workflows/baseline.yml`. |
| Registered with the graph | Graph operator | Add the repository, as lowercase `owner/name`, to the graph's registered repositories. An unregistered one is refused. |
| The pipeline's settings | Repository admin | Variable `GOVKIT_GRAPH_REPOSITORY` (the `owner/name`); secret `GOVKIT_PDG_URL` (the graph's address); variable `GOVKIT_PDG_AUDIENCE`, so the job signs in with its own identity and no secret is stored. |
| Tags only the right people can push | Repository admin | Restrict who may create, move or delete `baseline/*` tags. Whoever can push one decides what the graph holds as accepted. |

GovKit's own documentation is the source for these steps (`docs/BASELINE_PUBLISH.md` and the
comments in `ci/github/baseline.yml`, in the GovKit repository). Point to it; do not restate it.

You can tell whether the pipeline is there by looking for `.github/workflows/baseline.yml`.
If it is missing, say the repository cannot publish a baseline yet and name the steps above; the
package stays **not ready for commitment** until the baseline is confirmed in the graph.

## When a publish fails

The pipeline's job says why. The common cases, and what the person does:

| The graph says | What it means | What to do |
|---|---|---|
| The tag is not on or after the latest baseline | It was tagged on another branch, or on an older commit | Tag the current main branch with the next number |
| The tag is already held at another commit | The tag was moved | Never move a tag: tag again with the next number |
| The repository is unknown | It is not registered | Ask the graph operator to register it |
| No usable answer | The graph could not be reached | Run the job again; publishing twice changes nothing |

Report what the job said in the person's words, then read the graph back as `SKILL.md`
describes. Never report a baseline as published because the tag was pushed.
