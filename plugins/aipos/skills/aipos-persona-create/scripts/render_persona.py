#!/usr/bin/env python3
"""Check a persona set and render it as one offline, editable HTML page.

The page saves nothing anywhere: a person can edit it, print it to PDF, or download Markdown or
the edited record. This script refuses a record that could pass a guess off as a customer:

  * a statement marked E or I with no reference, or any E or I when there is only a description;
  * a quote with no reference, or text holding an email address or phone number;
  * a snapshot fact about a sensitive characteristic, or an age, education, location or family
    fact that no evidence supports;
  * more than four personas, anything but one primary, or "confirmed" with nobody named.

    python3 render_persona.py personas.json -o personas.html [--markdown personas.md]

Standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "assets"
CONTRACT = "persona-set.v1"
MODES = {"connected", "supplied", "described"}
BASES = {"E", "I", "A"}
MAX_PERSONAS = 4

COMMON = [
    ("job", "What they're trying to do"),
    ("goals", "Goals"),
    ("frustrations", "Frustrations"),
    ("today", "How they do it today"),
    ("success", "What success looks like"),
]
REACH = [
    ("information", "Where they look for information"),
    ("channels", "How to reach them"),
]
TYPES = {
    "user": ("User", [("scenario", "Key situation")]),
    "buyer": ("Buyer", [("criteria", "How they decide"), ("objections", "Likely objections"),
                        ("influencers", "Who else decides")]),
    "customer": ("Customer", [("values", "What they value"), ("worries", "What worries them")]),
    "internal": ("Internal user", [("constraints", "Rules they work within"),
                                   ("adoption", "What would help them adopt it")]),
}
SENSITIVE = re.compile(r"\b(gender|sex|race|ethnicity|religion|health|disability|sexual orientation|"
                       r"politic\w*|nationality)\b", re.I)
NEEDS_EVIDENCE = re.compile(r"\b(age|education|location|marital status|family|children)\b", re.I)
# ISO dates and year ranges have the shape of a phone number, so they are let through by name.
_DAY = r"(?:19|20)\d\d(?:-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01]))?"
CONTACT = re.compile(r"[\w.+-]+@[\w-]+\.\w+|(?<![\w-])(?!" + _DAY + r"(?: ?- ?" + _DAY + r")*(?![\w-]))"
                     r"\+?\d[\d ().-]{8,}\d(?![\w-])")
GENERIC_ROLES = ["user", "users", "customer", "customers"]


def layout(kind: str) -> list:
    return COMMON + TYPES[kind][1] + REACH


def _text(value: object, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}: needs text")
    if CONTACT.search(value):
        raise ValueError(f"{where}: looks like it holds an email address or phone number; remove it")
    return value


def _list(value: object, where: str) -> list:
    """A missing field is an empty list. Anything else that is not a list would break the page."""
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError(f"{where}: must be a list")
    return value


def _claim(claim: object, where: str, mode: str) -> None:
    if not isinstance(claim, dict):
        raise ValueError(f"{where}: must be an object with text, basis and refs")
    _text(claim.get("text"), where)
    _basis(claim, where, mode)


def _basis(claim: dict, where: str, mode: str) -> None:
    basis = claim.get("basis")
    if basis not in BASES:
        raise ValueError(f"{where}: basis must be E, I or A")
    refs = claim.get("refs") or []
    if not isinstance(refs, list) or not all(isinstance(r, str) and r.strip() for r in refs):
        raise ValueError(f"{where}: refs must be a list of references")
    if basis != "A" and mode == "described":
        raise ValueError(f"{where}: marked {basis}, but the only source is a description; mark it A")
    if basis != "A" and not refs:
        raise ValueError(f"{where}: marked {basis} with no reference; cite one or mark it A")


def validate(record: dict) -> dict:
    if not isinstance(record, dict) or record.get("contract") != CONTRACT:
        raise ValueError(f"expected a {CONTRACT} record")
    _text(record.get("product"), "product")
    source = record.get("source") or {}
    mode = source.get("mode")
    if mode not in MODES:
        raise ValueError(f"source.mode must be one of {sorted(MODES)}")
    if not isinstance(source.get("synthetic"), bool):
        raise ValueError("source.synthetic must say whether the evidence is synthetic")
    captured = datetime.fromisoformat(str(source.get("captured_at", "")).replace("Z", "+00:00"))
    if captured.tzinfo is None:
        raise ValueError("source.captured_at needs a timezone")

    personas = record.get("personas")
    if not isinstance(personas, list) or not 1 <= len(personas) <= MAX_PERSONAS:
        raise ValueError(f"a set holds one to {MAX_PERSONAS} personas")
    if sum(p.get("primary") is True for p in personas) != 1:
        raise ValueError("mark exactly one persona as primary")
    ids = [p.get("id") for p in personas]
    if not all(isinstance(i, str) and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", i) for i in ids):
        raise ValueError("every persona needs a lowercase, hyphenated id")
    if len(set(ids)) != len(ids):
        raise ValueError("persona ids must be unique")

    for p in personas:
        who = p["id"]
        if p.get("type") not in TYPES:
            raise ValueError(f"{who}: type must be one of {sorted(TYPES)}")
        if _text(p.get("role"), f"{who}.role").strip().lower() in GENERIC_ROLES:
            raise ValueError(f"{who}: name a specific role, not {p['role']!r}")
        if p.get("illustrative_name") is not None:
            _text(p["illustrative_name"], f"{who}.illustrative_name")
        _claim(p.get("summary"), f"{who}.summary", mode)
        quote = p.get("quote")
        if quote is not None:
            _text(quote.get("text"), f"{who}.quote")
            if mode == "described" or not str(quote.get("ref") or "").strip():
                raise ValueError(f"{who}.quote: a quote needs the source that contains it")
        for i, fact in enumerate(_list(p.get("snapshot"), f"{who}.snapshot")):
            where = f"{who}.snapshot[{i}]"
            _claim(fact, where, mode)
            label = _text(fact.get("label"), f"{where}.label")
            if SENSITIVE.search(label):
                raise ValueError(f"{where}: {label!r} is a sensitive characteristic; remove it")
            if NEEDS_EVIDENCE.search(label) and fact["basis"] != "E":
                raise ValueError(f"{where}: include {label!r} only when evidence supports it")
        sections = p.get("sections") or {}
        unknown = set(sections) - {key for key, _ in layout(p["type"])}
        if unknown:
            raise ValueError(f"{who}: sections not used for a {p['type']} persona: {sorted(unknown)}")
        for key, claims in sections.items():
            for i, claim in enumerate(_list(claims, f"{who}.{key}")):
                _claim(claim, f"{who}.{key}[{i}]", mode)
        traits = _list(p.get("traits"), f"{who}.traits")
        if len(traits) > 5:
            raise ValueError(f"{who}: at most five scales")
        for i, trait in enumerate(traits):
            where = f"{who}.traits[{i}]"
            _text(trait.get("low"), where)
            _text(trait.get("high"), where)
            if isinstance(trait.get("value"), bool) or trait.get("value") not in (1, 2, 3, 4, 5):
                raise ValueError(f"{where}: value must be a whole number from 1 to 5")
            _basis(trait, where, mode)
        for i, question in enumerate(_list(p.get("open_questions"), f"{who}.open_questions")):
            _text(question.get("text"), f"{who}.open_questions[{i}]")
            _text(question.get("owner"), f"{who}.open_questions[{i}].owner")
        if p.get("status") not in {"draft", "confirmed"}:
            raise ValueError(f"{who}: status must be draft or confirmed")
        if p["status"] == "confirmed":
            by = p.get("confirmed_by") or {}
            _text(by.get("role"), f"{who}.confirmed_by.role")
            date.fromisoformat(str(by.get("date", "")))
    return record


def _mark(claim: dict) -> str:
    refs = f" ({', '.join(claim['refs'])})" if claim.get("refs") else ""
    return f"[{claim['basis']}]{refs}"


def markdown(record: dict) -> str:
    source = record["source"]
    out = [f"# Personas: {record['product']}", "",
           f"Source: {source['mode']}{', synthetic' if source['synthetic'] else ''}. "
           f"Captured {source['captured_at']}. {source.get('note', '')}".rstrip(), "",
           "[E] a source shows it. [I] inferred from a source. [A] assumption.", ""]
    for p in record["personas"]:
        by = p.get("confirmed_by") or {}
        state = f"Confirmed by {by['role']}, {by['date']}" if p["status"] == "confirmed" else "Draft"
        out += [f"## {p['role']}", "",
                f"{TYPES[p['type']][0]} persona. {'Primary. ' if p.get('primary') else ''}{state}.", ""]
        if p.get("illustrative_name"):
            out += [f"Illustrative name: {p['illustrative_name']}", ""]
        out += [f"{p['summary']['text']} {_mark(p['summary'])}", ""]
        if p.get("quote"):
            out += [f"> {p['quote']['text']} ({p['quote']['ref']})", ""]
        if p.get("snapshot"):
            out += ["### At a glance", ""]
            out += [f"- {f['label']}: {f['text']} {_mark(f)}" for f in p["snapshot"]] + [""]
        for key, title in layout(p["type"]):
            claims = (p.get("sections") or {}).get(key) or []
            out += [f"### {title}", ""]
            out += [f"- {c['text']} {_mark(c)}" for c in claims] or ["Not known yet."]
            out += [""]
        if p.get("traits"):
            out += ["### How they work", ""]
            out += [f"- {t['low']} to {t['high']}: {t['value']} of 5 {_mark(t)}" for t in p["traits"]] + [""]
        if p.get("open_questions"):
            out += ["### Open questions", ""]
            out += [f"- {q['text']} Owner: {q['owner']}" for q in p["open_questions"]] + [""]
    return "\n".join(out)


def render(record: dict) -> str:
    view = {"record": record, "layout": {k: [[key, title] for key, title in layout(k)] for k in TYPES},
            "types": {k: v[0] for k, v in TYPES.items()},
            # The page applies these to edits, so it never saves a line this script would refuse.
            "rules": {"contact": CONTACT.pattern, "needs_evidence": NEEDS_EVIDENCE.pattern,
                      "generic_roles": GENERIC_ROLES}}
    # "<" is escaped so no text in the record can close the script element.
    data = json.dumps(view, ensure_ascii=False).replace("<", "\\u003c")
    page = (ASSETS / "template.html").read_text(encoding="utf-8")
    return (page.replace("/*STYLE*/", (ASSETS / "style.css").read_text(encoding="utf-8"))
                .replace("/*SCRIPT*/", (ASSETS / "persona.js").read_text(encoding="utf-8"))
                .replace("/*DATA*/", data))


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("record", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--markdown", type=Path)
    args = parser.parse_args(argv)
    try:
        record = validate(json.loads(args.record.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, AttributeError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    args.output.write_text(render(record), encoding="utf-8")
    if args.markdown:
        args.markdown.write_text(markdown(record), encoding="utf-8")
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
