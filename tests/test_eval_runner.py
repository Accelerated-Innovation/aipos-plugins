"""The eval runner's logic, tested without spending anything.

Everything here exercises the parts that decide *what gets sent* and *what
counts as already done* — request assembly, resume keys, the served-model
assertion. No test in this file calls a model: that is the runner's job, it
costs real money, and a suite that quietly billed the account on every `pytest`
would be its own defect.

What this cannot test is whether the coaching is any good. That needs the paid
run. See `evals/README.md`.
"""

import importlib.util
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def runner():
    spec = importlib.util.spec_from_file_location("run_evals", ROOT / "evals" / "run_evals.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["run_evals"] = mod
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------------ discovery

def test_every_skill_with_cases_is_discovered(runner):
    skills = runner.discover_skills()

    assert "aipos-feature-create" in skills
    assert "aipos-rapid-validation" in skills, "plugins other than govkit must be reachable"
    assert all((d / "SKILL.md").is_file() for d in skills.values())


def test_cases_load_from_every_discovered_skill(runner):
    """A skill whose cases fail to load would silently run zero cases and
    report a clean pass."""
    for name, path in runner.discover_skills().items():
        assert runner.load_cases(path), f"{name} discovered but yielded no cases"


# ------------------------------------------------------------------ request assembly

def test_the_system_prompt_is_the_whole_skill_package(runner):
    """A skill is SKILL.md *and* the references it tells the subject to read.

    aipos-feature-create names six, and says of one that it "is what the
    gates judge your Gherkin against". Sending only SKILL.md would have the
    subject work from memory and the judge grade the memory — which measures
    nothing about the shipped package.
    """
    skill_dir = runner.discover_skills()["aipos-feature-create"]
    case = runner.load_cases(skill_dir)[0]

    system, _user = runner.build_subject_request(skill_dir, case)

    assert (skill_dir / "SKILL.md").read_text(encoding="utf-8") in system
    for required in ("gherkin-authoring-standard.md", "spec-identifiers.md",
                     "feature-template.md", "gherkin-tagging.md",
                     "story-mapping.md", "tracker-adapters.md"):
        assert f'path="' in system and required in system, f"{required} not attached"


def test_references_outside_the_plugin_are_not_shipped(runner, tmp_path):
    """Same boundary the plugin tests enforce: a plugin installs on its own,
    so a path climbing into a sibling is not a resource this skill has."""
    plugin = tmp_path / "plugins" / "fake"
    skill = plugin / "skills" / "probe"
    skill.mkdir(parents=True)
    (plugin / "references").mkdir()
    (plugin / "references" / "inside.md").write_text("INSIDE", encoding="utf-8")
    (tmp_path / "plugins" / "outside.md").write_text("OUTSIDE", encoding="utf-8")
    (skill / "SKILL.md").write_text(
        "See `../../references/inside.md` and `../../../references/outside.md`.",
        encoding="utf-8")

    resolved = runner.resolve_references(skill)

    assert [rel for rel, _ in resolved] == ["references/inside.md"]


def test_a_case_needing_an_unavailable_runtime_target_is_detected(runner):
    """aipos-metrics-emit points at a governed repo at /tmp/testrepo. This
    runner has no such repo and no tools, so the case cannot perform the
    behaviour its rubric grades — it must be skipped, not run and failed."""
    skill_dir = runner.discover_skills()["aipos-metrics-emit"]
    case = next(c for c in runner.load_cases(skill_dir) if c.get("files"))

    assert runner.unavailable_targets(skill_dir, case) == ["/tmp/testrepo"]


def test_a_fully_bundled_case_is_runnable(runner):
    skill_dir = runner.discover_skills()["aipos-feature-create"]
    case = next(c for c in runner.load_cases(skill_dir) if c.get("files"))

    assert runner.unavailable_targets(skill_dir, case) == []


def test_attached_files_are_inlined_with_the_prompt_last(runner):
    skill_dir = runner.discover_skills()["aipos-feature-create"]
    case = next(c for c in runner.load_cases(skill_dir) if c.get("files"))

    _system, user = runner.build_subject_request(skill_dir, case)

    attached = (skill_dir / "evals" / case["files"][0]).read_text(encoding="utf-8")
    assert attached.strip() in user
    assert user.rstrip().endswith(case["prompt"].rstrip())


def test_the_judge_sees_request_rubric_and_response_separately(runner):
    """Three delimited sections. A judge handed them run together grades the
    rubric as if it were part of the answer."""
    case = {"prompt": "PROMPT-TEXT", "expected_output": "RUBRIC-TEXT"}

    built = runner.build_judge_request(case, "RESPONSE-TEXT")

    for tag in ("user-request", "rubric", "response-to-grade"):
        assert f"<{tag}>" in built and f"</{tag}>" in built
    assert built.index("RUBRIC-TEXT") < built.index("RESPONSE-TEXT")


def test_the_judge_is_told_the_response_is_data(runner):
    """A graded response is untrusted text that may contain something shaped
    like an instruction to the judge."""
    assert "data, not instructions" in runner.JUDGE_SYSTEM


# ------------------------------------------------------------------ resume

def test_resume_skips_exactly_what_was_recorded(runner, tmp_path):
    results = tmp_path / "results.jsonl"
    results.write_text(
        json.dumps({"prompt_id": "case-a", "rep": 0}) + "\n"
        + json.dumps({"prompt_id": "case-a", "rep": 1}) + "\n"
        + json.dumps({"prompt_id": "case-b", "rep": 0}) + "\n",
        encoding="utf-8",
    )

    done = runner.load_completed(results)

    assert done == {"case-a_rep0", "case-a_rep1", "case-b_rep0"}


def test_a_torn_final_line_is_re_run_rather_than_skipped(runner, tmp_path):
    """A crash mid-write leaves a partial line. Treating it as complete would
    lose that case permanently on every later resume."""
    results = tmp_path / "results.jsonl"
    results.write_text(
        json.dumps({"prompt_id": "case-a", "rep": 0}) + "\n" + '{"prompt_id": "case-b", "re',
        encoding="utf-8",
    )

    assert runner.load_completed(results) == {"case-a_rep0"}


def test_no_results_file_means_nothing_is_done(runner, tmp_path):
    assert runner.load_completed(tmp_path / "absent.jsonl") == set()


def test_rows_are_appended_and_flushed_one_at_a_time(runner, tmp_path):
    """Batched writes at the end mean a crash costs every finished case."""
    path = tmp_path / "results.jsonl"

    runner.append_row(path, {"prompt_id": "a", "rep": 0})
    runner.append_row(path, {"prompt_id": "b", "rep": 0})

    assert runner.load_completed(path) == {"a_rep0", "b_rep0"}


# ------------------------------------------------------------------ served-model assertion

@pytest.mark.parametrize(
    ("requested", "served", "ok"),
    [
        ("claude-opus-5", "claude-opus-5", True),
        ("claude-opus-5", "claude-opus-5-20260401", True),   # alias -> snapshot
        ("claude-opus-5", "claude-sonnet-5", False),         # silent substitution
        ("claude-opus-5", "claude-opus-4-8", False),
    ],
)
def test_a_substituted_model_is_refused(runner, requested, served, ok):
    """A provider fallback or capacity reroute invalidates the comparison, so
    it fails the attempt rather than being logged and scored."""
    assert runner.served_model_matches(requested, served) is ok


# ------------------------------------------------------------------ guards

def test_the_verdict_schema_forbids_extra_keys_and_requires_every_field(runner):
    schema = runner.VERDICT_SCHEMA

    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == {"passed", "score", "met", "missed", "reasoning"}


def test_the_schema_carries_no_numeric_bounds(runner):
    """Structured outputs reject `minimum`/`maximum` on a number — a live 400
    that no dry run surfaces. The range is enforced in check_verdict()
    instead, so the schema must not reintroduce them."""
    score = runner.VERDICT_SCHEMA["properties"]["score"]

    assert "minimum" not in score and "maximum" not in score
    assert runner.check_verdict({"passed": True, "score": 1.5, "missed": []}) is not None


def test_subject_and_judge_default_to_different_models(runner):
    """A model grading its own output agrees with itself more than it should."""
    assert runner.DEFAULT_SUBJECT_MODEL != runner.DEFAULT_JUDGE_MODEL


# ------------------------------------------------------------------ staleness

class _Args:
    def __init__(self, model="claude-opus-5", judge_model="claude-sonnet-5", turns=None):
        self.model, self.judge_model, self.turns = model, judge_model, turns


def test_changing_the_skill_invalidates_a_recorded_grade(runner, tmp_path, monkeypatch):
    """The defect that would make this harness worse than useless: edit a
    SKILL.md, re-run, and every case is skipped as already done while the old
    grade is presented as current."""
    skill_dir = runner.discover_skills()["aipos-feature-slice"]
    case = runner.load_cases(skill_dir)[0]
    before = runner.input_digest(skill_dir, case, _Args())

    skill_md = skill_dir / "SKILL.md"
    original = skill_md.read_text(encoding="utf-8")
    try:
        skill_md.write_text(original + "\n\nAn added coaching rule.\n", encoding="utf-8")
        after = runner.input_digest(skill_dir, case, _Args())
    finally:
        skill_md.write_text(original, encoding="utf-8")

    assert before != after


@pytest.mark.parametrize(
    "args",
    [_Args(model="claude-sonnet-5"), _Args(judge_model="claude-haiku-4-5")],
    ids=["subject-model", "judge-model"],
)
def test_changing_either_model_invalidates_a_recorded_grade(runner, args):
    """A grade means 'this model, judged by that one'. Reusing it across a
    model swap silently compares two different things."""
    skill_dir = runner.discover_skills()["aipos-feature-slice"]
    case = runner.load_cases(skill_dir)[0]

    assert runner.input_digest(skill_dir, case, _Args()) != runner.input_digest(
        skill_dir, case, args)


def test_a_row_with_a_stale_digest_does_not_count_as_done(runner, tmp_path):
    results = tmp_path / "results.jsonl"
    runner.append_row(results, {"prompt_id": "c", "rep": 0, "input_digest": "OLD"})

    assert runner.load_completed(results, {"c_rep0": "NEW"}) == set()
    assert runner.load_completed(results, {"c_rep0": "OLD"}) == {"c_rep0"}


# ------------------------------------------------------------------ verdict sanity

@pytest.mark.parametrize(
    ("verdict", "why"),
    [
        ({"passed": True, "score": 1.5, "missed": []}, "score above 1"),
        ({"passed": True, "score": -0.2, "missed": []}, "negative score"),
        ({"passed": True, "score": "high", "missed": []}, "non-numeric score"),
        ({"passed": True, "score": 0.4, "missed": ["a claim"]}, "passed with a missed claim"),
        ({"passed": False, "score": 1.0, "missed": []}, "failed with everything met"),
    ],
)
def test_an_inconsistent_verdict_is_a_grader_error(runner, verdict, why):
    """A schema keeps the shape; it cannot keep the verdict self-consistent.
    Recording one of these would launder a bad grade into the results."""
    assert runner.check_verdict(verdict) is not None, why


def test_a_coherent_verdict_passes(runner):
    assert runner.check_verdict(
        {"passed": False, "score": 0.5, "missed": ["one claim"]}) is None
    assert runner.check_verdict({"passed": True, "score": 1.0, "missed": []}) is None


# ------------------------------------------------------------------ multi-turn

def test_a_proceed_nudge_exists_and_matches_the_skills_own_protocol(runner):
    """Several skills document a Proceed protocol treating "proceed" as
    confirmation of the most recent summary. The nudge has to be that word,
    not an invented instruction that steers the answer."""
    assert runner.PROCEED_NUDGE.strip().lower().startswith("proceed")
    assert len(runner.PROCEED_NUDGE) < 200, "a nudge long enough to coach is not a nudge"


def test_turns_defaults_to_two_so_an_interactive_skill_can_deliver(runner):
    """These skills are designed to pause and ask. Graded on the first message
    alone, a legitimate question reads as a missing deliverable."""
    assert runner.DEFAULT_TURNS == 2


def test_the_turn_count_changes_the_input_digest(runner):
    """A grade means "this many turns". Reusing a one-turn result for a
    two-turn run would compare two different things."""
    skill_dir = runner.discover_skills()["aipos-rapid-validation"]
    case = runner.load_cases(skill_dir)[0]

    case = {k: v for k, v in case.items() if k not in ("follow_ups", "evaluation_stage")}
    one = runner.input_digest(skill_dir, case, _Args(turns=1))
    two = runner.input_digest(skill_dir, case, _Args(turns=2))

    assert one != two


def test_every_assistant_turn_is_graded_not_just_the_last(runner):
    """The artifact may arrive in turn 2 while the reasoning that justifies it
    was in turn 1. Grading only the last message would lose half the answer."""
    joined = runner.join_turns(["first part", "second part"])

    assert "first part" in joined and "second part" in joined
    assert json.loads(joined) == [
        {"role": "assistant", "content": "first part"},
        {"role": "user", "content": runner.PROCEED_NUDGE},
        {"role": "assistant", "content": "second part"},
    ]


def test_judge_sees_supplied_evidence_not_just_the_prompt(runner):
    case = {"prompt": "Review it", "expected_output": "Use actual evidence"}
    built = runner.build_judge_request(case, "Answer", user_input="Fixture: 42 measured cases\nReview it")
    assert "Fixture: 42 measured cases" in built


def test_judge_input_contract_changes_invalidate_previous_grades(runner, monkeypatch):
    skill = runner.discover_skills()["aipos-rapid-validation"]
    case = runner.load_cases(skill)[0]
    before = runner.input_digest(skill, case, _Args())
    monkeypatch.setattr(runner, "JUDGE_INPUT_CONTRACT", "Another transcript format")
    assert runner.input_digest(skill, case, _Args()) != before


def test_judge_token_ceiling_invalidates_only_changed_requests(runner):
    skill = runner.discover_skills()["aipos-feature-slice"]
    case = runner.load_cases(skill)[0]
    args = _Args()
    before = runner.input_digest(skill, case, args)
    args.judge_max_tokens = 16000
    assert runner.input_digest(skill, case, args) == before
    args.judge_max_tokens = 32000
    assert runner.input_digest(skill, case, args) != before


def test_large_judge_budget_uses_streaming_and_preserves_request(runner):
    import asyncio
    from types import SimpleNamespace

    request = {"model": "judge", "max_tokens": 32000,
               "messages": [{"role": "user", "content": "Grade this"}]}
    response = object()
    seen = []

    class Stream:
        async def __aenter__(self):
            return self

        async def __aexit__(self, *exc):
            return False

        async def get_final_message(self):
            return response

    def stream(**kwargs):
        seen.append(kwargs)
        return Stream()

    client = SimpleNamespace(messages=SimpleNamespace(stream=stream))
    assert asyncio.run(runner.judge_completion(client, **request)) is response
    assert seen == [request]


@pytest.mark.parametrize("status,passed,expected", [
    ("ok", True, 0), ("truncated", True, 1), ("ok", False, 1),
])
def test_cached_results_still_report_failure_without_model_calls(runner, tmp_path, status, passed, expected):
    import asyncio
    from types import SimpleNamespace

    name = "aipos-exploration-planning"
    skill = runner.discover_skills()[name]
    case = runner.load_cases(skill)[0]
    args = SimpleNamespace(list=False, skill=name, case=case["name"],
                           out=str(tmp_path), variant="cached", model="subject",
                           judge_model="judge", turns=None, reps=1, execute=True)
    runner.append_row(tmp_path / name / "cached" / "results.jsonl", {
        "prompt_id": case["name"], "rep": 0, "status": status, "passed": passed,
        "input_digest": runner.input_digest(skill, case, args),
    })
    assert asyncio.run(runner.main_async(args)) == expected


def test_regrading_reuses_only_matching_actual_subject_inputs(runner, tmp_path):
    skill = runner.discover_skills()["aipos-rapid-validation"]
    case = runner.load_cases(skill)[0]
    args = _Args(turns=2)
    system, user = runner.build_subject_request(skill, case)
    trace = [
        {"role": "system", "content": f"[{skill.name}/SKILL.md]\n\n{system}"},
        {"role": "user", "content": user},
        {"role": "assistant", "content": "First answer"},
        {"role": "user", "content": case["follow_ups"][0]},
        {"role": "assistant", "content": "Second answer"},
        {"role": "system", "content": "[judge rubric]"},
        {"role": "assistant", "content": "old judgment"},
    ]
    (tmp_path / "traces").mkdir()
    path = tmp_path / "traces" / f"{runner.case_key(case, 0)}.json"
    path.write_text(json.dumps(trace))
    runner.append_row(tmp_path / "results.jsonl", {
        "prompt_id": case["name"], "rep": 0, "turns": 2,
        "model": args.model, "stop_reasons": ["end_turn", "end_turn"],
    })
    answers, _ = runner.reusable_subject(tmp_path, skill, case, 0, args)
    assert answers == ["First answer", "Second answer"]
    trace[1]["content"] = "Different evidence"
    path.write_text(json.dumps(trace))
    with pytest.raises(ValueError, match="fixture changed"):
        runner.reusable_subject(tmp_path, skill, case, 0, args)


def test_regrading_refuses_missing_source_results(runner, tmp_path):
    skill = runner.discover_skills()["aipos-rapid-validation"]
    case = runner.load_cases(skill)[0]
    with pytest.raises(ValueError, match="no completed source"):
        runner.reusable_subject(tmp_path, skill, case, 0, _Args())


def test_a_single_turn_is_joined_without_decoration(runner):
    """When the skill delivered immediately, what is graded must be exactly
    what it said — no harness scaffolding leaking into the rubric match."""
    assert runner.join_turns(["only answer"]).strip() == "only answer"


def test_the_proceed_nudge_is_part_of_the_input_digest(runner, monkeypatch):
    """The nudge is sent to the subject, so it shapes the interaction being
    graded. Changing it and reusing an old grade compares two different runs."""
    skill_dir = runner.discover_skills()["aipos-rapid-validation"]
    case = runner.load_cases(skill_dir)[0]
    before = runner.input_digest(skill_dir, case, _Args())

    monkeypatch.setattr(runner, "PROCEED_NUDGE", "carry on then")

    assert runner.input_digest(skill_dir, case, _Args()) != before


# ------------------------------------------------------------------ claim-by-claim grading

def test_a_case_can_declare_separately_checkable_claims(runner):
    """A rubric packed into one paragraph gets one holistic verdict, and a
    judge forming an impression rounds up. Enumerated claims are graded one
    at a time."""
    case = {"expected_output": "prose", "claims": ["first claim", "second claim"]}

    assert runner.case_claims(case) == ["first claim", "second claim"]


def test_a_prose_only_case_still_works(runner):
    """Existing cases carry no `claims` list and must keep grading."""
    assert runner.case_claims({"expected_output": "the whole rubric"}) is None


def test_the_judge_sees_claims_numbered(runner):
    """Numbered, so a verdict can point at one unambiguously."""
    built = runner.build_judge_request(
        {"prompt": "P", "expected_output": "ignored", "claims": ["alpha", "beta"]}, "RESPONSE")

    assert "1. alpha" in built and "2. beta" in built
    assert "RESPONSE" in built


def test_the_score_is_arithmetic_over_claims_not_a_judgement(runner):
    """The defect this replaces: a judge scoring good prose 1.0 against a
    rubric whose structural claims it did not meet."""
    verdicts = [{"index": 1, "met": True, "why": ""}, {"index": 2, "met": False, "why": "no"},
                {"index": 3, "met": True, "why": ""}, {"index": 4, "met": True, "why": ""}]

    passed, score, missed = runner.grade_claims(verdicts, ["a", "b", "c", "d"])

    assert passed is False
    assert score == 0.75
    assert missed == ["b"]


def test_all_claims_met_is_the_only_pass(runner):
    verdicts = [{"index": 1, "met": True, "why": ""}, {"index": 2, "met": True, "why": ""}]

    passed, score, _missed = runner.grade_claims(verdicts, ["a", "b"])

    assert passed is True and score == 1.0


def test_a_missing_verdict_counts_as_unmet_rather_than_being_dropped(runner):
    """A judge that returns three verdicts for four claims has not graded the
    fourth. Scoring 3/3 would turn its omission into a perfect score."""
    verdicts = [{"index": 1, "met": True, "why": ""}, {"index": 2, "met": True, "why": ""}]

    passed, score, missed = runner.grade_claims(verdicts, ["a", "b", "c"])

    assert passed is False
    assert score == round(2 / 3, 3)
    assert "c" in missed


def test_contradictory_verdicts_for_one_claim_do_not_pass_it(runner):
    """A judge returning both met and unmet for the same claim has not
    decided. Letting the met entry win turns an unresolved grading into a
    pass."""
    verdicts = [{"index": 1, "met": True, "why": "yes"},
                {"index": 1, "met": False, "why": "actually no"},
                {"index": 2, "met": True, "why": "yes"}]

    passed, score, missed = runner.grade_claims(verdicts, ["a", "b"])

    assert passed is False
    assert "a" in missed
    assert score == 0.5


def test_a_duplicate_agreeing_verdict_is_not_treated_as_a_conflict(runner):
    """Two identical verdicts are redundant, not contradictory."""
    verdicts = [{"index": 1, "met": True, "why": "yes"},
                {"index": 1, "met": True, "why": "yes again"}]

    passed, score, _missed = runner.grade_claims(verdicts, ["a"])

    assert passed is True and score == 1.0


def test_the_judge_contract_is_part_of_the_input_digest(runner, monkeypatch):
    """Changing the judge's instructions or its output schema changes what a
    grade means. Resume must not present a grade from the old contract as
    current."""
    skill_dir = runner.discover_skills()["aipos-rapid-validation"]
    case = next(c for c in runner.load_cases(skill_dir) if c.get("claims"))
    before = runner.input_digest(skill_dir, case, _Args())

    monkeypatch.setattr(runner, "CLAIMS_JUDGE_SYSTEM", runner.CLAIMS_JUDGE_SYSTEM + " Be lenient.")

    assert runner.input_digest(skill_dir, case, _Args()) != before


def test_the_reasoning_for_a_met_claim_is_kept(runner):
    """A trace exists so a pass can be audited. Discarding why a claim passed
    leaves only the number — which is what reading traces was meant to avoid."""
    verdicts = [{"index": 1, "met": True, "why": "cites the qualified reference"},
                {"index": 2, "met": False, "why": "no revision recorded"}]

    kept = runner.verdict_reasoning(verdicts, ["a", "b"])

    assert "cites the qualified reference" in kept
    assert "no revision recorded" in kept


def test_scripted_replies_and_stage_are_judged_and_fingerprinted(runner):
    skill = runner.discover_skills()['aipos-feature-create']
    case = dict(runner.load_cases(skill)[0], follow_ups=['Primary user: adjuster.'],
                evaluation_stage='Draft after persona confirmation')
    args = _Args()
    before = runner.input_digest(skill, case, args)
    conversation = runner.join_turns(['Who uses it?', 'Draft'], runner.case_follow_ups(case, args))
    request = runner.build_judge_request(case, conversation)
    assert json.loads(conversation)[1] == {'role': 'user', 'content': 'Primary user: adjuster.'}
    assert 'Draft after persona confirmation' in request
    case['follow_ups'] = ['Primary user: supervisor.']
    assert runner.input_digest(skill, case, args) != before
    case['follow_ups'] = ['Primary user: adjuster.']
    case['evaluation_stage'] = 'Intake only'
    assert runner.input_digest(skill, case, args) != before


@pytest.mark.parametrize('replies', ['proceed', [None], [''], ['   ']])
def test_invalid_scripted_replies_fail_before_calls(runner, replies):
    with pytest.raises(ValueError, match='follow_ups'):
        runner.case_follow_ups({'name': 'probe', 'follow_ups': replies}, _Args())


def test_intake_stops_at_one_turn_and_cli_cannot_change_its_stage(runner):
    case = {'name': 'intake', 'follow_ups': []}
    assert runner.case_follow_ups(case, _Args()) == []
    with pytest.raises(ValueError, match='conflicts'):
        runner.case_follow_ups(case, _Args(turns=2))
    assert runner.case_follow_ups({'name': 'legacy'}, _Args()) == ['proceed']


def test_subject_budget_changes_invalidate_prior_results(runner):
    skill = runner.discover_skills()['aipos-feature-create']
    case = runner.load_cases(skill)[0]
    args = _Args()
    before = runner.input_digest(skill, case, args)
    args.subject_max_tokens = 32000
    assert runner.input_digest(skill, case, args) != before


def test_conversation_cannot_hide_a_missing_user_reply(runner):
    with pytest.raises(ValueError, match='actual assistant turns'):
        runner.join_turns(['First', 'Second'], [])


@pytest.mark.parametrize('replies', [[], ['Primary user: adjuster.', 'Draft with those facts.']])
def test_execution_sends_authored_replies_and_preserves_them_in_trace(runner, tmp_path, monkeypatch, replies):
    """A scripted interview must send exactly its replies, without an extra proceed."""
    import asyncio
    import copy
    from contextlib import asynccontextmanager
    from types import SimpleNamespace

    @asynccontextmanager
    async def timeout(_seconds):
        yield

    # The offline suite also supports Python 3.9; this test exercises dialogue,
    # not asyncio's timeout implementation or the optional provider SDK.
    monkeypatch.setattr(asyncio, 'timeout', timeout, raising=False)
    monkeypatch.setitem(sys.modules, 'anthropic', SimpleNamespace(APIStatusError=type('APIStatusError', (Exception,), {})))
    requests = []
    verdict = {'passed': True, 'score': 1.0, 'met': ['script followed'], 'missed': [], 'reasoning': 'complete'}

    async def completion(_client, **request):
        requests.append(copy.deepcopy(request))
        body = json.dumps(verdict) if request['model'] == 'judge' else f'Answer {len(requests)}'
        return SimpleNamespace(model=request['model'], stop_reason='end_turn',
                               content=[SimpleNamespace(type='text', text=body)],
                               usage=SimpleNamespace(input_tokens=2, output_tokens=3))

    async def once(fn, **_kwargs):
        return await fn(), 0

    monkeypatch.setattr(runner, 'judge_completion', completion)
    monkeypatch.setattr(runner, 'call_with_backoff', once)
    skill = runner.discover_skills()['aipos-feature-create']
    case = dict(runner.load_cases(skill)[0], follow_ups=replies, evaluation_stage='Authored stage')
    args = SimpleNamespace(model='subject', judge_model='judge', turns=None,
                           timeout_s=10, variant='offline', subject_max_tokens=32000,
                           judge_max_tokens=16000)
    args._digests = {runner.case_key(case, 0): runner.input_digest(skill, case, args)}
    paths = {'results': tmp_path / 'results.jsonl', 'errors': tmp_path / 'errors.jsonl',
             'traces': tmp_path / 'traces'}
    async def execute():
        await runner.run_case(None, skill, case, 0, args, asyncio.Semaphore(1), paths)

    asyncio.run(execute())
    subjects = requests[:-1]
    assert len(subjects) == len(replies) + 1
    assert [m['content'] for m in subjects[-1]['messages'][2::2]] == replies
    assert all(r['max_tokens'] == 32000 for r in subjects)
    judge_input = requests[-1]['messages'][0]['content']
    assert 'Authored stage' in judge_input
    assert all(reply in judge_input for reply in replies)
    trace = json.loads((paths['traces'] / f'{runner.case_key(case, 0)}.json').read_text())
    assert [t['content'] for t in trace[3:-2] if t['role'] == 'user'] == replies
    result = runner.read_rows(paths['results'])[0]
    assert result['passed'] is True
    assert result['usage']['output_tokens'] == 3 * (len(replies) + 1)
    assert result['follow_ups'] == replies


def test_reply_length_covers_every_assistant_turn(runner):
    rows = [{"turn_words": runner.turn_words(["one two three", "one\n\ntwo"])},
            {"turn_words": runner.turn_words(["word " * 10])}]

    assert rows[0]["turn_words"] == [3, 2]
    assert runner.reply_length_summary(rows) == (
        "reply length: median 3 words, longest 10 (3 turns)")


def test_reply_length_is_omitted_for_results_recorded_without_it(runner):
    assert runner.reply_length_summary([{"passed": True}]) is None
