const view = JSON.parse(document.getElementById("data").textContent);
const record = view.record;
const $ = (id) => document.getElementById(id);
let current = Math.max(0, record.personas.findIndex((p) => p.primary));
let editing = false;

const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text != null) node.textContent = text;
  return node;
};
const MEANING = { E: "A source shows it", I: "Inferred from a source", A: "Assumption" };
const mark = (claim) => {
  const node = el("b", `mark ${claim.basis}`, claim.basis);
  node.title = MEANING[claim.basis] + (claim.refs?.length ? `: ${claim.refs.join(", ")}` : "");
  node.setAttribute("aria-label", node.title);
  if (claim.refs?.length) node.dataset.refs = claim.refs.join(", "); // printed beside the mark
  return node;
};
const CONTACT = new RegExp(view.rules.contact), NEEDS_EVIDENCE = new RegExp(view.rules.needs_evidence, "i");
// Why the renderer would refuse this edit, or null.
const refusal = (claim, key, value) => {
  if (CONTACT.test(value)) return "That looks like it holds an email address or phone number.";
  if (key === "role" && view.rules.generic_roles.includes(value.toLowerCase())) return `Name a specific role, not "${value}".`;
  if (NEEDS_EVIDENCE.test(claim.label || "")) return `"${claim.label}" is included only when a source supports it. Change it in the record, with its source.`;
  return null;
};
const notice = (text) => { $("notice").textContent = text; $("notice").hidden = !text; };
// An edited line no longer says what its source said, so its mark drops to an assumption.
const editable = (p, claim, key = "text") => {
  const node = el("span", "", claim[key]);
  node.dataset.path = key;
  node.contentEditable = editing ? "plaintext-only" : "false";
  node.addEventListener("blur", () => {
    const value = node.textContent.trim();
    if (!value) { node.textContent = claim[key]; return; }
    if (value === claim[key]) return;
    const why = refusal(claim, key, value);
    if (why) { node.textContent = claim[key]; notice(`Edit not kept. ${why}`); return; }
    notice("");
    claim[key] = value;
    if ("basis" in claim) { claim.basis = "A"; claim.refs = []; }
    p.status = "draft"; delete p.confirmed_by; // whoever confirmed it did not confirm this wording
    setTimeout(draw, 0);
  });
  return node;
};
const all = (p) => [p.summary, ...(p.snapshot || []), ...Object.values(p.sections || {}).flat(), ...(p.traits || [])];
const state = (p) => p.status === "confirmed" ? `Confirmed by ${p.confirmed_by.role}, ${p.confirmed_by.date}` : "Draft";

function card(p, index) {
  const root = el("article", "card");
  root.hidden = index !== current;
  const top = el("div", "top");
  const initials = p.role.split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase();
  const badge = el("div", "badge", initials);
  badge.setAttribute("aria-hidden", "true");
  const head = el("div");
  const title = el("h2"); title.append(editable(p, p, "role"));
  const named = p.illustrative_name ? ` · "${p.illustrative_name}" (illustrative name)` : "";
  head.append(title, el("p", "meta", `${view.types[p.type]} persona${p.primary ? " · Primary" : ""} · ${state(p)}${named}`));
  const summary = el("p", "summary"); summary.append(editable(p, p.summary), " ", mark(p.summary));
  head.append(summary); top.append(badge, head); root.append(top);

  if (p.quote) {
    const quote = el("blockquote", "", `“${p.quote.text}”`);
    quote.append(el("cite", "", `Source: ${p.quote.ref}`)); root.append(quote);
  }
  if (p.snapshot?.length) {
    const list = el("dl");
    for (const fact of p.snapshot) {
      const item = el("div"), value = el("dd");
      value.append(editable(p, fact), " ", mark(fact));
      item.append(el("dt", "", fact.label), value); list.append(item);
    }
    root.append(list);
  }
  const claims = all(p), guesses = claims.filter((c) => c.basis === "A").length;
  if (guesses * 2 > claims.length) {
    root.append(el("p", "warn", `${guesses} of ${claims.length} statements are assumptions. Treat this persona as something to test, not a description of real customers.`));
  }
  const grid = el("div", "grid");
  for (const [key, name] of view.layout[p.type]) {
    const block = el("section"); block.append(el("h3", "", name));
    const items = p.sections?.[key] || [];
    if (items.length) {
      const list = el("ul");
      for (const claim of items) { const row = el("li"); row.append(editable(p, claim), mark(claim)); list.append(row); }
      block.append(list);
    } else block.append(el("p", "none", "Not known yet"));
    grid.append(block);
  }
  if (p.traits?.length) {
    const block = el("section"); block.append(el("h3", "", "How they work"));
    for (const t of p.traits) {
      const row = el("div", "trait"), dots = el("div", "dots");
      dots.setAttribute("role", "img"); dots.setAttribute("aria-label", `${t.value} of 5`);
      for (let i = 1; i <= 5; i++) dots.append(el("i", i === t.value ? "on" : ""));
      row.append(el("span", "", t.low), dots, el("span", "", t.high), mark(t)); block.append(row);
    }
    grid.append(block);
  }
  if (p.open_questions?.length) {
    const block = el("section"); block.append(el("h3", "", "Open questions"));
    const list = el("ul");
    for (const q of p.open_questions) list.append(el("li", "", `${q.text} (${q.owner})`));
    block.append(list); grid.append(block);
  }
  root.append(grid);
  return root;
}

function draw() {
  $("product").textContent = `Personas for ${record.product}`;
  const s = record.source;
  const fresh = Date.now() - Date.parse(s.captured_at) <= 24 * 60 * 60 * 1000;
  const stale = fresh ? "" : ` This capture is more than 24 hours old: ${s.mode === "connected" ? "re-read the graph" : "check the source again"} before relying on it.`;
  $("provenance").textContent = `${{ connected: "From graph reads", supplied: "From supplied evidence", described: "From a description only" }[s.mode]}${s.synthetic ? ", synthetic" : ""}. Captured ${s.captured_at.slice(0, 10)}.${s.note ? ` ${s.note}` : ""}${stale}`;
  $("tabs").replaceChildren(...(record.personas.length < 2 ? [] : record.personas.map((p, i) => {
    const tab = el("button", "", p.role + (p.primary ? " (primary)" : ""));
    tab.setAttribute("aria-current", String(i === current));
    tab.addEventListener("click", () => { current = i; draw(); });
    return tab;
  })));
  $("cards").replaceChildren(...record.personas.map(card));
  document.body.classList.toggle("editing", editing);
}

function toMarkdown() {
  const m = (c) => `[${c.basis}]${c.refs?.length ? ` (${c.refs.join(", ")})` : ""}`;
  const out = [`# Personas: ${record.product}`, "", $("provenance").textContent, "", "[E] a source shows it. [I] inferred from a source. [A] assumption.", ""];
  for (const p of record.personas) {
    out.push(`## ${p.role}`, "", `${view.types[p.type]} persona. ${p.primary ? "Primary. " : ""}${state(p)}.`, "");
    if (p.illustrative_name) out.push(`Illustrative name: ${p.illustrative_name}`, "");
    out.push(`${p.summary.text} ${m(p.summary)}`, "");
    if (p.quote) out.push(`> ${p.quote.text} (${p.quote.ref})`, "");
    if (p.snapshot?.length) out.push("### At a glance", "", ...p.snapshot.map((f) => `- ${f.label}: ${f.text} ${m(f)}`), "");
    for (const [key, name] of view.layout[p.type]) {
      const items = p.sections?.[key] || [];
      out.push(`### ${name}`, "", ...(items.length ? items.map((c) => `- ${c.text} ${m(c)}`) : ["Not known yet."]), "");
    }
    if (p.traits?.length) out.push("### How they work", "", ...p.traits.map((t) => `- ${t.low} to ${t.high}: ${t.value} of 5 ${m(t)}`), "");
    if (p.open_questions?.length) out.push("### Open questions", "", ...p.open_questions.map((q) => `- ${q.text} Owner: ${q.owner}`), "");
  }
  return out.join("\n");
}
function save(name, text, type) {
  const link = el("a");
  link.href = URL.createObjectURL(new Blob([text], { type }));
  link.download = name; link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}
const slug = record.product.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "product";
$("edit").addEventListener("click", () => {
  editing = !editing;
  $("edit").textContent = editing ? "Done editing" : "Edit";
  $("edit").setAttribute("aria-pressed", String(editing)); draw();
});
$("pdf").addEventListener("click", () => window.print());
$("md").addEventListener("click", () => save(`${slug}.personas.md`, toMarkdown(), "text/markdown"));
$("json").addEventListener("click", () => save(`${slug}.personas.json`, JSON.stringify(record, null, 2), "application/json"));
draw();
