---
name: aipos-persona-create
description: "Create or revise one to four one-page personas from a plain-language description, research notes or a Product Definition Graph problem, with the evidence behind every statement marked and gaps left open. Use for 'make a persona', 'who is our customer', user, buyer, customer or internal-user profiles, or reviewing an existing persona. Interviews and other research belong to aipos-rapid-validation; choosing the target segment to aipos-product-strategy; journeys to aipos-workflow-create."
---

# AIPOS Persona Create

The user describes a customer in their own words and gets a complete one-page persona back, ready
to edit and share. It should feel as quick as an online persona generator. The difference is that
every statement shows whether evidence supports it, so nobody mistakes a guess for a customer.

> "AI acts. Evidence informs. Humans govern." — AIPOS Canon

## Scope and handoffs

This skill owns one artifact: a **persona set** of one to four personas for one product or
opportunity. Read `references/persona-record.md` before drafting; it holds the fields for each
persona type and the record shape the renderer checks.

- Interviews, surveys and sizing belong to `aipos-rapid-validation`. This skill lists what is
  missing and hands it over.
- Choosing which segment to pursue belongs to `aipos-product-strategy`.
- The journey a persona follows belongs to `aipos-workflow-create`, which names actors by role.
- Epics, features and prototype briefs use the confirmed persona's role. They do not redefine it.

The graph holds persona names and a confidence for each problem. This skill reads them. It has no
way to save a persona to the graph, so a confirmed persona is a document the team passes on.

## Instructions

1. **Pick the type.** User, buyer, customer or internal user. Infer it when the request makes it
   clear and say which you chose. The type decides which sections appear.
2. **Take a plain-language description.** If the user has not given enough to start, ask at most
   three questions, together in one message: who is this person and what is their role; what are
   they trying to do and what gets in the way; what do you have that shows it (notes, tickets, a
   graph problem, or nothing yet)? "Nothing yet" is a fine answer. Never make the user fill in a
   form field by field.
3. **Read the evidence.** Read everything supplied. With a connected Product Definition Graph and
   a named problem, call `get_problem` and `list_evidence`; use the persona names exactly as they
   come back, with their confidence. A failed read is reported, never treated as "none". Say which
   sources you could not open.
4. **Draft the whole persona in one pass.** Fill every section for the type. Mark each statement:
   - `[E]` a cited source shows it. It needs at least one reference.
   - `[I]` inferred from cited evidence. It also needs a reference: what it was inferred from.
   - `[A]` an assumption, including anything that rests only on the user's description.

   Where nothing is known, write "Not known yet" and add an open question with an owner. Three
   honest lines are better than eight plausible ones.
5. **Keep the set small.** Split only when two groups have different goals or would need a
   different product, and say why. Merge personas that differ only in age or job title. Mark
   exactly one as primary. Ask when the evidence does not settle which.
6. **Show it, then let the user change anything.** Give the persona as text in the chat, in the
   order in `references/persona-record.md`. When the session can write files and run Python, also
   save the record and run `python3 scripts/render_persona.py <personas.json> -o <personas.html>`
   (resolve `scripts/` against this skill's own folder). The page is an **offline HTML file** to
   open in a browser, under `../../references/panel-contract.md`: the user can edit any line (an
   edit the renderer would refuse is not kept, and the page says why), save it as a PDF, or download Markdown or the edited record. If the renderer refuses the
   record, fix what it names.
7. **Take edits back.** A line the user rewrites becomes `[A]` unless they give a source for it.
   Tell them which lines changed marks. Re-render from the updated record.
8. **Confirm.** Ask the Product Manager to confirm each persona.
   Record the role and the date only after they say yes. Until then the status is `draft`. If
   most lines are `[A]`, say so plainly before asking: it is a starting point to test, not a
   description of real customers.
9. **Hand off.** Name the primary persona's role for the epic, features, journey and prototype
   brief, and list the assumptions worth testing first for `aipos-rapid-validation`.

## Output

Text in the chat by default. Files when the user asks or the page is useful:
`<product>.personas.json` (the record), `.personas.html` (the page) and `.personas.md`
(`--markdown`). The text answer is complete without them.

## Examples

- "Make a persona for the team leads who run our customers' support desks."
- "Here are six interview notes. Who are our users, and which one should we design for?"
- "We sell to CFOs of mid-size manufacturers. Create a buyer persona."
- "Review this persona and tell me what's a guess."

## Guardrails

- Never present a persona as a real person. The heading is a role. Add a first name only if the
  user asks, and label it illustrative. Never add a photo.
- Never invent a quote, statistic, source or reference. A quote appears only when a source
  contains it word for word and it identifies nobody.
- Never include gender, ethnicity, religion, health, sexual orientation or political views. Include
  age, education, location or family situation only when evidence shows it changes what the person
  needs.
- Never copy names, emails, phone numbers or other personal details from the evidence.
- Never raise an `[A]` to `[I]` or `[E]` without a reference.
- Never mark a persona confirmed on the user's behalf, or claim it was saved to the graph.
