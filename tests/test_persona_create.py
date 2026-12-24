"""The persona renderer refuses records that pass a guess off as a customer.

These assert behavior on records, never the wording of the instructions.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import pathlib

import pytest

from skill_paths import skill_path

FIXTURE = pathlib.Path(__file__).resolve().parent / "fixtures" / "persona" / "personas.json"


@pytest.fixture(scope="module")
def renderer():
    script = skill_path("aipos-persona-create") / "scripts" / "render_persona.py"
    spec = importlib.util.spec_from_file_location("render_persona", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def record():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def lead(record):
    return record["personas"][0]


def test_a_complete_set_renders_one_self_contained_page(renderer, record):
    page = renderer.render(renderer.validate(record))
    assert "Support team lead" in page and "Head of Support" in page
    for placeholder in ("/*STYLE*/", "/*SCRIPT*/", "/*DATA*/"):
        assert placeholder not in page
    assert "http://" not in page and "https://" not in page


def test_record_text_cannot_close_the_script_element(renderer, record):
    lead(record)["summary"]["text"] = "</script><script>alert(1)</script>"
    assert "</script><script>alert(1)" not in renderer.render(renderer.validate(record))


def test_markdown_carries_every_statement_with_its_mark(renderer, record):
    text = renderer.markdown(renderer.validate(record))
    for persona in record["personas"]:
        for claims in persona["sections"].values():
            for claim in claims:
                assert f"{claim['text']} [{claim['basis']}]" in text
    assert "Not known yet." in text


def _no_ref(r): lead(r)["sections"]["goals"][0]["refs"] = []
def _described(r): r["source"]["mode"] = "described"
def _quote(r): lead(r)["quote"]["ref"] = ""
def _email(r): lead(r)["sections"]["goals"][0]["text"] = "Ask jordan.p@example.com"
def _phone(r): lead(r)["sections"]["goals"][0]["text"] = "Call +1 (404) 555-0100"
def _sensitive(r): lead(r)["snapshot"][0]["label"] = "Gender"
def _age(r): lead(r)["snapshot"][3]["label"] = "Age"
def _two_primary(r): r["personas"][1]["primary"] = True
def _no_primary(r): lead(r)["primary"] = False
def _confirmed(r): lead(r)["status"] = "confirmed"
def _generic(r): lead(r)["role"] = "Users"
def _wrong_section(r): lead(r)["sections"]["objections"] = []
def _five(r): r["personas"] = [dict(copy.deepcopy(lead(r)), id=f"p-{i}", primary=i == 0) for i in range(5)]
def _scale(r): lead(r)["traits"][0]["value"] = 9


@pytest.mark.parametrize("break_it", [
    _no_ref, _described, _quote, _email, _phone, _sensitive, _age, _two_primary, _no_primary,
    _confirmed, _generic, _wrong_section, _five, _scale,
])
def test_misleading_records_are_refused(renderer, record, break_it):
    break_it(record)
    with pytest.raises(ValueError):
        renderer.validate(record)


@pytest.mark.parametrize("text", ["8 to 12 agents", "200 to 1,000 people", "2024-2025 budget", "$20,000 to $50,000",
                                  "Leads the release on 2026-12-24", "Budget for 2024 - 2025",
                                  "Review at 2026-12-24 10:00", "2026-12-01 - 2026-12-24"])
def test_ordinary_numbers_are_not_mistaken_for_phone_numbers(renderer, record, text):
    lead(record)["snapshot"][0]["text"] = text
    renderer.validate(record)


@pytest.mark.parametrize("text", ["Call 404-555-0100", "Call 404 555 0100", "2026-12-24 404 555 0100",
                                  "Call 2024-2025-1234"])
def test_a_phone_number_is_refused_even_beside_a_date(renderer, record, text):
    lead(record)["snapshot"][0]["text"] = text
    with pytest.raises(ValueError, match="phone number"):
        renderer.validate(record)


@pytest.mark.parametrize("field", ["snapshot", "traits", "open_questions"])
def test_a_field_that_is_not_a_list_is_refused_even_when_empty(renderer, record, field):
    for empty in ({}, ""):
        lead(record)[field] = empty
        with pytest.raises(ValueError, match=field):
            renderer.validate(record)
    lead(record)[field] = []
    renderer.validate(record)
    del lead(record)[field]
    renderer.validate(record)


def test_a_section_that_is_not_a_list_is_refused(renderer, record):
    lead(record)["sections"]["goals"] = {}
    with pytest.raises(ValueError, match="goals"):
        renderer.validate(record)


def test_confirmation_with_a_role_and_date_is_accepted(renderer, record):
    lead(record).update(status="confirmed", confirmed_by={"role": "Product Manager", "date": "2026-12-24"})
    assert "Confirmed by Product Manager, 2026-12-24" in renderer.markdown(renderer.validate(record))


def test_the_command_writes_both_files_and_reports_refusals(renderer, record, tmp_path, capsys):
    page, notes = tmp_path / "p.html", tmp_path / "p.md"
    assert renderer.main([str(FIXTURE), "-o", str(page), "--markdown", str(notes)]) == 0
    assert page.is_file() and notes.is_file()
    _no_ref(record)
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps(record), encoding="utf-8")
    assert renderer.main([str(bad), "-o", str(tmp_path / "no.html")]) == 2
    assert "goals" in capsys.readouterr().err and not (tmp_path / "no.html").exists()
