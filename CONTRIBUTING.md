# Contributing to AIPOS

Thanks for helping improve AIPOS. This repo is a [Claude Code plugin marketplace](https://code.claude.com/docs/en/plugin-marketplaces); most contributions are new or improved **skills** inside the single `aipos` plugin.

## Repository layout

```
.claude-plugin/marketplace.json   # marketplace catalog (one aipos entry)
plugins/aipos/                    # all twenty-one aipos-* skills
  .claude-plugin/plugin.json      # plugin manifest (bump version on release)
  references/                     # plugin-wide references shared by several skills
  skills/<skill-name>/SKILL.md    # one folder per skill; loads automatically
templates/skill-template/         # copy this to start a new skill
tests/                            # deterministic checks for the bundled skill scripts
viewers/journey/                  # source of the journey diagram viewer (never shipped)
```

Guidance that more than one skill depends on belongs in `plugins/aipos/references/`, not copied into each skill. A skill reaches it with a relative path — `../../references/<file>.md`. `plugins/aipos/references/gherkin-authoring-standard.md` is the worked example: one Gherkin authoring standard, cited by five skills, restated by none.

## Adding or changing a skill

1. Create `plugins/aipos/skills/aipos-<your-skill-name>/SKILL.md`, copying [`templates/skill-template/SKILL.md`](templates/skill-template/SKILL.md) as a starting point.
2. Keep the frontmatter `description` specific — it is the only text Claude sees when deciding whether to load the skill, so state the requested action, useful input context, result, and nearest competing boundary. Avoid broad noun-only triggers.
3. Put any supporting material in the skill folder: `references/` for rubrics/checklists the skill reads at runtime, `evals/` for evaluation cases and sample inputs.
4. Skills load automatically from a plugin's `skills/` directory — you don't need to register them anywhere.

For selection changes, use the [skill ownership model](docs/workflow.md#ownership-and-handoffs)
and add contrasting prompts to [the routing cases](evals/routing/README.md).
Routing cases test which skill loads; per-skill cases test its behavior after loading.

## Before you open a PR

Validate the marketplace and plugin manifests, and run the deterministic checks:

```bash
claude plugin validate .
claude plugin validate plugins/aipos

python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

The `pytest` suite covers the bundled Python scripts — Gherkin ingestion fidelity (`repo_ingest.py`) and the feature-map renderer (`render_map.py`). It asserts behavior and semantic preservation, never instructional wording: a test that matched a heading or a phrase in a `SKILL.md` would pass while the tool silently broke. It runs offline and calls no model.

Each skill's `evals/evals.json` is a separate, **model-graded** pass. Those cases need a model and are not part of the deterministic gate; when you run them, say which cases ran and what the results were. Never report an eval as passing unless it actually ran.

`evals/run_evals.py` is what runs them:

```bash
python -m pip install -r requirements-evals.txt
python evals/run_evals.py --skill aipos-feature-create             # dry run, free
python evals/run_evals.py --skill aipos-feature-create --execute   # real calls, real money
```

`--execute` is required to spend anything. The skill's `SKILL.md` becomes the system prompt and a **different** model grades the response against the case's `expected_output`. Results and full traces land in `.claude/hillclimb/<skill>/<variant>/` (gitignored) — read the traces, not just the score. Details and the limits of what a passing run proves: [`evals/README.md`](evals/README.md).

A model-graded case grades what a response *says*. A claim about what a skill *calls* — never
writes, never applies a correction, declines an advertised tool — needs a tool-use trace:
`evals/run_traces.py` runs the skill in a real Claude Code session against the mock read server
and checks the calls it made ([details](evals/README.md#tool-use-traces)).

It is deliberately **not** a required check. The merge gate stays offline and key-free; the eval job is `workflow_dispatch`. Run it when a change touches coaching behaviour and paste the result into the PR.

### The journey viewer

`aipos-map-render` draws its L1 / L2 / L3 journey diagram with React Flow. The viewer's source lives in [`viewers/journey/`](viewers/journey/) and is built into one committed bundle in `plugins/aipos/skills/aipos-map-render/scripts/assets/`, which the renderer inlines so every map stays a single offline file. Users never need Node; contributors changing the viewer do:

```bash
cd viewers/journey
npm ci
npm test               # vitest: levels, scope and highlighting
npm run build          # rewrites scripts/assets/ — commit the result
npm run check-bundle   # fails if the committed bundle is not what the source builds
node check-page.mjs <map.html> [screenshot-dir]   # drives a rendered map in Chrome
```

The bundle, its CSS and `THIRD_PARTY_NOTICES.txt` are build output: review them as generated code and never edit them by hand. Every fact the diagram shows is computed in Python by `journey_graph.py` and tested in `pytest`; the viewer only lays it out and handles selection. When the graph model changes, regenerate the viewer's test fixture with `python tests/test_render_journeys.py --write-viewer-fixture` — a pytest fails until you do. Keep dependencies pinned and permissively licensed, and keep the bundle under the ceiling `tests/test_render_journeys.py` sets.

Then check:

- [ ] `claude plugin validate .` passes.
- [ ] `python -m pytest tests -q` passes.
- [ ] If the change touches `viewers/journey/`, `npm test` and `npm run check-bundle` pass there, and you looked at a rendered map with `check-page.mjs`.
- [ ] If the change touches coaching behaviour (a `SKILL.md`, a reference it reads, or an eval case), ran `evals/run_evals.py` for the affected skill and reported which cases ran, the models used, and the results — or said plainly that it was not run.
- [ ] JSON files (`marketplace.json`, `plugin.json`, any `evals.json`) are valid and consistent (names, descriptions, keywords).
- [ ] Bumped `version` in the affected plugin's `.claude-plugin/plugin.json` if the change touches anything under `plugins/` — see [Releases](#releases). CI fails the PR otherwise.
- [ ] Updated the [README](README.md) and any relevant `references/` if behavior changed.

## Continuous integration

Every pull request runs four jobs from [`.github/workflows/validate.yml`](.github/workflows/validate.yml): `claude plugin validate` (static structural validation of the manifests), `pytest` against `tests/`, the journey viewer's `npm test` plus a rebuild that fails if the committed bundle is stale, and the `version-bump` check that fails a plugin change without a version increase. All must pass before merge, and none needs an API key or network access at test time beyond installing pinned packages.

## Commit and PR conventions

- Keep commits focused and messages descriptive.
- Describe the user-facing effect of the change in the PR body, not just the files touched.
- One skill or one coherent change per PR where practical.

## Releases

**A version bump is a release.** Claude Code updates an installed plugin only when its `version` changes: a commit that edits a plugin without bumping it never reaches anyone who already has that version, while fresh installs pick it up from `main` — so one version number would mean two different plugins ([docs](https://code.claude.com/docs/en/plugins/host-marketplace#release-a-new-version)). So:

- **Every change under `plugins/` bumps `version`** in that plugin's `.claude-plugin/plugin.json` — patch for fixes and wording, minor for new behavior or renames, major for breaking changes to scripts or file formats. The `version-bump` CI job fails a PR that changes plugin files without raising it. Changes outside `plugins/` (docs, tests, evals, the viewer source) need no bump.
- **The version lives only in `plugin.json`.** Do not add one to the `marketplace.json` entry; Claude Code ignores it there, and a test enforces this.
- **Merging the bump releases it.** The marketplace installs from `main`; users receive it on their next `claude plugin marketplace update`, or automatically if they turned on auto-update.

Record each release:

1. In the bumping PR, add an *Updating to X.Y.Z* section to [`docs/rollout.md`](docs/rollout.md) — renames, moved files, and anything else an existing user must act on.
2. After it merges, tag the merge commit and publish a GitHub release from that section:

   ```bash
   git switch main && git pull --ff-only
   git tag -a vX.Y.Z -m "aipos X.Y.Z"
   git push origin vX.Y.Z
   gh release create vX.Y.Z --title "aipos X.Y.Z" --notes-file <notes.md>
   ```

Tags do not change what users install; they mark what each version was, so versions can be diffed, referenced, and restored.

### Skill releases pinned by the engine

A skill the discovery engine hosts in-process (first: `aipos-opportunity-package`, per
discovery-engine ADR-AIG-044) also has its own release line, separate from the plugin's: a
`soaa/manifest.yaml` in the skill folder, four `soaa-*` keys under `metadata` in its `SKILL.md`
frontmatter, and a tag `skill-<short-name>-v<semver>` whose GitHub release states the package
digest. The engine vendors that folder byte for byte and verifies the digest at startup, so a
release is never edited in place: a change is a new version, a new tag and a new digest.

To cut one, bump `identity.version`, `identity.release_id` and `identity.provenance.tag` in the
manifest, then re-stamp `soaa-manifest-digest` (the SHA-256 of the manifest's exact bytes) and
`soaa-release-id` in `SKILL.md`. `tests/test_skill_release_contract.py` fails until they agree
and refuses anything the engine would: a symlink, a script, an executable bit, a `#!`, an
unmapped read. After the plugin bump merges, tag the merge commit and publish the digest:

```bash
cd plugins/aipos/skills/<skill>
find . -type f -print0 | LC_ALL=C sort -z | xargs -0 shasum -a 256 | shasum -a 256
git tag -a skill-<short-name>-vX.Y.Z -m "<skill> X.Y.Z"
git push origin skill-<short-name>-vX.Y.Z
gh release create skill-<short-name>-vX.Y.Z --title "<skill> X.Y.Z" --notes "SHA-256: <digest>"
```

The digest is the SHA-256 of the `sha256sum` listing of every regular file in the folder,
ordered by the bytes of its `./` path. `shasum -a 256` (stock macOS) and `sha256sum` (GNU
coreutils) print the same `<hex>  ./<path>` lines, so either gives the same digest; the manifest
and the engine state the `sha256sum` form. It covers `SKILL.md`, the manifest and `evals/`, so
it cannot be stored inside the package; the release notes and `docs/rollout.md` carry it.

## License

By contributing, you agree that your contributions are licensed under the [MIT License](LICENSE).

### The Cluster Review board

`viewers/cluster-review/` owns the dependency-free source of `aipos-problem-clustering`'s
offline board. Run `python viewers/cluster-review/build.py` after source edits (`--check` is
the pytest freshness gate) and `node --test viewers/cluster-review/model.test.mjs` for the
board logic. To drive a rendered board in Chrome:

```bash
python plugins/aipos/skills/aipos-problem-clustering/scripts/render_board.py \
  viewers/cluster-review/fixtures/demo-review.json -o /tmp/board.html
node viewers/cluster-review/check-page.mjs /tmp/board.html [screenshot-dir]
```

It reuses the journey viewer's pinned Playwright and the local Chrome. The board is an offline
snapshot; see `plugins/aipos/references/panel-contract.md` before adding another view.

### The portfolio prototype

`viewers/portfolio/` owns the dependency-free HTML/CSS/JS source for the portfolio skill.
Run `python viewers/portfolio/build.py` after source edits; `--check` checks packaged asset
freshness. Run `node --test viewers/portfolio/model.test.mjs` for the ten deterministic query
oracles and boundary cases. The root pytest suite checks packaging, renderer integrity and
script escaping. No production graph or model calls are involved.

Render with the skill's `scripts/render_dashboard.py` and inspect the HTML. The optional browser
check is `node viewers/portfolio/check-page.mjs <absolute-html-path> <screenshot-directory>`; it
reuses the journey viewer's pinned Playwright installation and the locally installed Chrome.
The shipped renderer itself needs only Python 3.11+ and a browser.
