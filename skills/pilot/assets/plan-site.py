#!/usr/bin/env python3
"""Render a work file's plan as one self-contained HTML page for review.

    python3 plan-site.py docs/work/001-export-invoices.md [more work files] [--out .pilot/plan]

The work file stays the source of truth: this page is a view of it and is never committed.
Standard library only. The page works from a file:// URL, with no server and no network.
"""
import hashlib
import html
import json
import os
import re
import sys

PLAN_PARTS = ("approach", "choices", "steps", "risks", "outside check", "target")
ITEM_HEAD = re.compile(r"^([A-Z]{1,2}\d+)\s*[:.]\s*(.+)$")
FIELD = re.compile(r"^- \*\*([^*]+?):?\*\*:?\s*(.*)$")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+(.*)$")
SAFE_HREF = re.compile(r"^(https?://|mailto:|#|\.{0,2}/|[\w.-]+(/|\.\w+|$))", re.I)


# ---------- Markdown to HTML (the subset work files use) ----------

class Md:
    def __init__(self, link_base, out_dir, ids):
        self.link_base, self.out_dir, self.ids = link_base, out_dir, ids

    def href(self, target):
        if not SAFE_HREF.match(target) or target.lower().startswith("javascript:"):
            return "#"
        if re.match(r"^(https?://|mailto:|#)", target, re.I):
            return target
        path, _, frag = target.partition("#")
        resolved = os.path.normpath(os.path.join(self.link_base, path))
        rel = os.path.relpath(resolved, self.out_dir).replace(os.sep, "/")
        return rel + ("#" + frag if frag else "")

    def inline(self, text):
        text = html.escape(text, quote=False)
        stash = []

        def keep(markup):
            stash.append(markup)
            return "\x00%d\x00" % (len(stash) - 1)

        text = re.sub(r"`([^`]+)`", lambda m: keep("<code>%s</code>" % m.group(1)), text)
        text = re.sub(
            r"\[([^\]]+)\]\(([^)\s]+)\)",
            lambda m: keep('<a href="%s">%s</a>' % (html.escape(self.href(html.unescape(m.group(2)))), m.group(1))),
            text,
        )
        text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
        text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
        text = re.sub(
            r"\b([A-Z]{1,2}\d+)\b",
            lambda m: '<a class="ref" href="#%s">%s</a>' % (m.group(1), m.group(1)) if m.group(1) in self.ids else m.group(1),
            text,
        )
        return re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m.group(1))], text)

    def list_html(self, items):
        def li(text):
            box = re.match(r"^\[([ xX])\]\s+(.*)$", text, re.S)
            if box:
                mark = "done" if box.group(1) != " " else "todo"
                return '<li class="task %s">%s</li>' % (mark, self.inline(box.group(2)))
            return "<li>%s</li>" % self.inline(text)

        def build(i, indent):
            tag = "ol" if items[i][1] else "ul"
            parts = ["<%s>" % tag]
            while i < len(items) and items[i][0] >= indent:
                if items[i][0] > indent and len(parts) > 1:
                    sub, i = build(i, items[i][0])
                    parts[-1] = parts[-1][:-5] + sub + "</li>"
                    continue
                parts.append(li(items[i][2]))
                i += 1
            parts.append("</%s>" % tag)
            return "".join(parts), i

        return build(0, items[0][0])[0]

    def table_html(self, rows):
        def cells(row):
            return [c.strip() for c in row.strip().strip("|").split("|")]

        head, body = cells(rows[0]), [cells(r) for r in rows[2:]]
        out = ['<div class="table"><table><thead><tr>']
        out += ["<th>%s</th>" % self.inline(c) for c in head]
        out.append("</tr></thead><tbody>")
        for row in body:
            out.append("<tr>%s</tr>" % "".join("<td>%s</td>" % self.inline(c) for c in row))
        out.append("</tbody></table></div>")
        return "".join(out)

    def blocks(self, text):
        lines, out, i = text.strip("\n").split("\n"), [], 0
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                i += 1
            elif line.lstrip().startswith("```"):
                j = i + 1
                while j < len(lines) and not lines[j].lstrip().startswith("```"):
                    j += 1
                out.append("<pre><code>%s</code></pre>" % html.escape("\n".join(lines[i + 1:j]), quote=False))
                i = j + 1
            elif re.match(r"^#{3,6}\s", line):
                level = min(len(line) - len(line.lstrip("#")) + 1, 6)
                out.append("<h%d>%s</h%d>" % (level, self.inline(line.lstrip("#").strip()), level))
                i += 1
            elif line.lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]*-[\s:|-]*\|?\s*$", lines[i + 1]):
                j = i
                while j < len(lines) and lines[j].lstrip().startswith("|"):
                    j += 1
                out.append(self.table_html(lines[i:j]))
                i = j
            elif LIST_ITEM.match(line):
                items = []
                while i < len(lines) and lines[i].strip():
                    m = LIST_ITEM.match(lines[i])
                    if m:
                        items.append([len(m.group(1)), m.group(2)[0].isdigit(), m.group(3)])
                    elif lines[i].startswith(" "):
                        items[-1][2] += " " + lines[i].strip()
                    else:
                        break
                    i += 1
                out.append(self.list_html(items))
            elif line.startswith(">"):
                j = i
                while j < len(lines) and lines[j].startswith(">"):
                    j += 1
                out.append("<blockquote>%s</blockquote>" % self.blocks("\n".join(l[1:].lstrip() for l in lines[i:j])))
                i = j
            else:
                j = i
                while j < len(lines) and lines[j].strip() and not re.match(r"^(#{3,6}\s|```|>|\s*([-*+]|\d+[.)])\s)", lines[j]):
                    j += 1
                j = max(j, i + 1)
                out.append("<p>%s</p>" % self.inline(" ".join(l.strip() for l in lines[i:j])))
                i = j
        return "\n".join(out)


# ---------- Work file to structure ----------

def split_on(text, marker):
    """Split text on lines starting with marker. Returns (preamble, [(heading, body)])."""
    pre, parts, current = [], [], None
    fenced = False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
        if not fenced and line.startswith(marker + " "):
            current = [line[len(marker) + 1:].strip(), []]
            parts.append(current)
        elif current is None:
            pre.append(line)
        else:
            current[1].append(line)
    return "\n".join(pre), [(h, "\n".join(b)) for h, b in parts]


def parse(path):
    raw = open(path, encoding="utf-8").read()
    meta, body = {}, raw
    if raw.startswith("---\n") and "\n---\n" in raw[4:]:
        front, body = raw[4:].split("\n---\n", 1)
        for line in front.split("\n"):
            if ":" in line:
                key, value = line.split(":", 1)
                meta[key.strip()] = value.split(" #")[0].strip()
    title = next((l[2:].strip() for l in body.split("\n") if l.startswith("# ")), os.path.basename(path))
    sections = {h.lower(): b for h, b in split_on(body, "##")[1]}
    plan_intro, plan_parts = split_on(sections.get("plan", ""), "###")
    plan = []
    for heading, part in plan_parts:
        intro, items = split_on(part, "####")
        parsed = []
        for head, item_body in items:
            m = ITEM_HEAD.match(head)
            fields, rest, last = [], [], None
            for line in item_body.split("\n"):
                f = FIELD.match(line)
                if f:
                    last = [f.group(1).strip(), f.group(2)]
                    fields.append(last)
                elif last is not None and line.startswith("  ") and line.strip():
                    last[1] += " " + line.strip()
                else:
                    last = None
                    rest.append(line)
            parsed.append({
                "id": m.group(1) if m else "",
                "title": m.group(2) if m else head,
                "fields": fields,
                "rest": "\n".join(rest),
            })
        plan.append({"name": heading, "intro": intro, "items": parsed})
    return {
        "path": path, "raw": raw, "meta": meta, "title": title, "sections": sections,
        "plan_intro": plan_intro, "plan": plan,
        "version": hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8],
    }


# ---------- Structure to page ----------

def plain(text):
    return re.sub(r"[`*]", "", text)


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def render(work, out_dir):
    ids = {item["id"] for part in work["plan"] for item in part["items"] if item["id"]}
    md = Md(os.path.dirname(os.path.abspath(work["path"])), os.path.abspath(out_dir), ids)
    esc = html.escape
    nav, main, review = [], [], []

    def section(anchor, title, body, kicker=""):
        review.append({"id": anchor, "title": title, "kind": "section"})
        return (
            '<section class="block reviewable" id="%s" data-id="%s"><header>%s<h2>%s</h2></header>%s</section>'
            % (anchor, anchor, '<p class="kicker">%s</p>' % esc(kicker) if kicker else "", esc(title), body)
        )

    def part_named(name):
        return next((p for p in work["plan"] if p["name"].lower() == name), None)

    def field_value(item, name):
        return next((v for k, v in item["fields"] if k.lower() == name), "")

    def item_html(item, kind):
        anchor = item["id"] or slug(item["title"])
        review.append({"id": anchor, "title": plain(item["title"]), "kind": kind})
        needs_you = kind == "choice" and "need" in field_value(item, "status").lower()
        rows = "".join(
            "<div><dt>%s</dt><dd>%s</dd></div>" % (esc(k), md.inline(v))
            for k, v in item["fields"] if k.lower() != "status"
        )
        return (
            '<article class="item reviewable %s%s" id="%s" data-id="%s" data-kind="%s">'
            '<header><span class="badge">%s</span><h3>%s</h3>%s</header>%s%s</article>'
            % (
                kind, " needs-you" if needs_you else "", esc(anchor), esc(anchor), kind,
                esc(item["id"] or kind), md.inline(item["title"]),
                '<span class="flag">Needs your call</span>' if needs_you else "",
                "<dl>%s</dl>" % rows if rows else "",
                md.blocks(item["rest"]) if item["rest"].strip() else "",
            )
        )

    def plan_part(name, kind, title, lead):
        part = part_named(name)
        if not part or not (part["items"] or part["intro"].strip()):
            return
        body = '<p class="lead">%s</p>' % esc(lead)
        if part["intro"].strip():
            body += md.blocks(part["intro"])
        body += "".join(item_html(i, kind) for i in part["items"])
        nav.append((slug(title), title, [(i["id"] or slug(i["title"]), (i["id"] + " " if i["id"] else "") + plain(i["title"])) for i in part["items"]]))
        main.append('<section class="group" id="%s"><h2>%s <span class="count">%d</span></h2>%s</section>' % (slug(title), esc(title), len(part["items"]), body))

    def text_of(name):
        part = part_named(name)
        return (part["intro"] if part else "").strip()

    sec = work["sections"]
    choices, steps, risks = (part_named(n) or {"items": []} for n in ("choices", "steps", "risks"))
    needs_you = [i for i in choices["items"] if "need" in field_value(i, "status").lower()]

    # 1. Overview: the answer first, then what is asked of the reader.
    facts = "".join(
        '<div class="fact"><dt>%s</dt><dd>%s</dd></div>' % (label, md.blocks(text))
        for label, text in (
            ("Outcome", sec.get("outcome", "")),
            ("How we will know", sec.get("signal", "")),
            ("Target", text_of("target")),
            ("Approach", text_of("approach")),
            ("Outside check", text_of("outside check")),
        ) if text.strip()
    )
    counts = "".join(
        '<a class="stat" href="#%s"><b>%d</b> %s</a>' % (anchor, len(part["items"]), label)
        for anchor, label, part in (("choices", "choices made", choices), ("steps", "steps", steps), ("risks", "risks covered", risks))
        if part["items"]
    )
    ask = ""
    if needs_you:
        ask = '<div class="callout"><strong>%d choice%s your call:</strong> %s</div>' % (
            len(needs_you), " needs" if len(needs_you) == 1 else "s need",
            ", ".join('<a href="#%s">%s %s</a>' % (esc(i["id"]), esc(i["id"]), md.inline(i["title"])) for i in needs_you),
        )
    how = (
        '<ol class="how"><li>Read the choices first: they are what is cheapest to change now.</li>'
        "<li>Comment on anything, or mark a choice to change. Each item has an id you can quote.</li>"
        "<li>Copy your review from the bar at the bottom and paste it to the agent. Nothing is built until you approve.</li></ol>"
    )
    nav.append(("overview", "Overview", []))
    main.append(section("overview", "Overview", '<dl class="facts">%s</dl><div class="stats">%s</div>%s%s' % (facts, counts, ask, how), "Read this first"))

    # 2 to 4. The plan, ordered by how much a change costs: choices, then steps, then risks.
    plan_part("choices", "choice", "Choices", "What was decided and why, with what was turned down. Change these before anything else.")
    plan_part("steps", "step", "Steps", "The order of the build. Each step ends in a check that passes or fails.")
    plan_part("risks", "risk", "Risks", "What the red team found, and how the plan covers it.")

    known = set(PLAN_PARTS)
    extra = [p for p in work["plan"] if p["name"].lower() not in known]
    if work["plan_intro"].strip() or extra:
        body = md.blocks(work["plan_intro"]) if work["plan_intro"].strip() else ""
        for p in extra:
            body += "<h3>%s</h3>%s" % (esc(p["name"]), md.blocks(p["intro"] + "\n" + "\n".join("#### %s\n%s" % ((i["id"] + ": " if i["id"] else "") + i["title"], "\n".join("- **%s**: %s" % (k, v) for k, v in i["fields"]) + "\n" + i["rest"]) for i in p["items"])))
        nav.append(("plan-notes", "Plan notes", []))
        main.append(section("plan-notes", "Plan notes", body))

    # 5. Scope: what done means and what is left out.
    scope = [(name, sec[name.lower()]) for name in ("Acceptance criteria", "Out of scope", "Needs") if sec.get(name.lower(), "").strip()]
    if scope:
        nav.append(("scope", "Scope", [(slug(n), n) for n, _ in scope]))
        main.append('<section class="group" id="scope"><h2>Scope</h2><p class="lead">What done means, what is left out, and what the work depends on.</p>%s</section>'
                    % "".join(section(slug(n), n, md.blocks(t)) for n, t in scope))

    # 6. Record: what has already been asked and answered.
    if sec.get("decisions", "").strip():
        nav.append(("record", "Decisions so far", []))
        main.append(section("record", "Decisions so far", md.blocks(sec["decisions"]), "Already asked and answered"))

    nav_html = "".join(
        '<li><a href="#%s">%s</a>%s</li>' % (
            a, esc(t),
            "<ul>%s</ul>" % "".join('<li><a href="#%s">%s</a></li>' % (esc(ca), esc(ct)) for ca, ct in kids) if kids else "",
        )
        for a, t, kids in nav
    )
    data = {"file": work["path"].replace(os.sep, "/"), "version": work["version"], "items": review}
    page = TEMPLATE
    for key, value in (
        ("%TITLE%", esc(work["title"])),
        ("%STATUS%", esc(work["meta"].get("status", ""))),
        ("%FILE%", esc(data["file"])),
        ("%VERSION%", work["version"]),
        ("%NAV%", nav_html),
        ("%MAIN%", "\n".join(main)),
        ("%DATA%", json.dumps(data).replace("</", "<\\/")),
    ):
        page = page.replace(key, value)
    return page


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Plan review: %TITLE%</title>
<style>
:root { color-scheme: light dark; --bg:#fbfaf8; --panel:#fff; --ink:#1c1b19; --soft:#5f5b54; --line:#e4e0d8; --accent:#3d4fd6; --accent-soft:#eceefd; --warn:#a15c00; --warn-soft:#fdf3e1; --ok:#1d7a4a; }
@media (prefers-color-scheme: dark) { :root { --bg:#151514; --panel:#1e1e1c; --ink:#ecebe7; --soft:#a5a199; --line:#33322f; --accent:#9aa6ff; --accent-soft:#262a4d; --warn:#f0b35a; --warn-soft:#3a2c12; --ok:#6fd19c; } }
* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 1.5rem; }
body { margin:0; background:var(--bg); color:var(--ink); font:16px/1.6 ui-sans-serif, system-ui, -apple-system, 'Segoe UI', sans-serif; }
a { color:var(--accent); text-decoration-thickness:1px; text-underline-offset:2px; }
code { font:0.88em ui-monospace, SFMono-Regular, Menlo, monospace; background:var(--accent-soft); padding:0.1em 0.35em; border-radius:4px; }
pre { background:var(--panel); border:1px solid var(--line); border-radius:8px; padding:0.9rem 1rem; overflow:auto; }
pre code { background:none; padding:0; }
.layout { display:grid; grid-template-columns:17rem minmax(0,1fr); max-width:78rem; margin:0 auto; }
nav { position:sticky; top:0; align-self:start; height:100vh; overflow:auto; padding:1.75rem 1.25rem 6rem; border-right:1px solid var(--line); font-size:0.9rem; }
nav .file { color:var(--soft); font-size:0.78rem; word-break:break-all; margin:0 0 1.25rem; }
nav ul { list-style:none; margin:0; padding:0; }
nav > ul > li { margin-bottom:0.8rem; }
nav > ul > li > a { font-weight:650; color:var(--ink); text-decoration:none; }
nav ul ul { margin-top:0.25rem; border-left:1px solid var(--line); }
nav ul ul a { display:block; padding:0.18rem 0 0.18rem 0.75rem; margin-left:-1px; border-left:2px solid transparent; color:var(--soft); text-decoration:none; }
nav a.here { color:var(--accent); border-left-color:var(--accent); }
nav a.noted::after { content:''; display:inline-block; width:0.45rem; height:0.45rem; margin-left:0.4rem; border-radius:50%; background:var(--warn); }
main { padding:2rem 2.5rem 9rem; min-width:0; }
.top h1 { font-size:1.9rem; line-height:1.2; margin:0 0 0.4rem; letter-spacing:-0.01em; }
.top p { margin:0; color:var(--soft); font-size:0.9rem; }
.pill { display:inline-block; padding:0.05rem 0.55rem; border:1px solid var(--line); border-radius:99px; font-size:0.78rem; margin-right:0.4rem; }
section.group, section.block { margin-top:2.75rem; }
section.group > section.block { margin-top:1.25rem; }
h2 { font-size:1.35rem; margin:0 0 0.5rem; }
h3 { font-size:1.05rem; margin:0; }
h4, h5, h6 { font-size:0.95rem; margin:1rem 0 0.3rem; }
.count { font-size:0.8rem; font-weight:500; color:var(--soft); border:1px solid var(--line); border-radius:99px; padding:0.05rem 0.5rem; vertical-align:middle; }
.kicker { text-transform:uppercase; letter-spacing:0.08em; font-size:0.72rem; color:var(--soft); margin:0 0 0.2rem; }
.lead { color:var(--soft); margin:0 0 1rem; max-width:44rem; }
.block, .item { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:1.25rem 1.4rem; }
.block > p, .block li, .item p, .item li, dd { max-width:46rem; }
.item { margin-top:0.9rem; }
.item > header { display:flex; flex-wrap:wrap; align-items:baseline; gap:0.6rem; margin-bottom:0.6rem; }
.badge { font:650 0.78rem ui-monospace, SFMono-Regular, Menlo, monospace; background:var(--accent-soft); color:var(--accent); padding:0.1rem 0.45rem; border-radius:6px; }
.flag { font-size:0.75rem; font-weight:650; color:var(--warn); background:var(--warn-soft); padding:0.1rem 0.5rem; border-radius:99px; }
.item.needs-you { border-color:var(--warn); }
.item.changed { border-color:var(--warn); box-shadow:inset 3px 0 0 var(--warn); }
dl { margin:0; }
.item dl > div { display:grid; grid-template-columns:8.5rem minmax(0,1fr); gap:0.75rem; padding:0.45rem 0; border-top:1px solid var(--line); }
.item dl > div:first-child { border-top:0; }
dt { color:var(--soft); font-size:0.85rem; font-weight:600; }
dd { margin:0; }
.facts .fact { padding:0.7rem 0; border-top:1px solid var(--line); }
.facts .fact:first-child { border-top:0; padding-top:0; }
.facts dt { text-transform:uppercase; letter-spacing:0.06em; font-size:0.72rem; margin-bottom:0.15rem; }
.facts dd p { margin:0.2rem 0; }
.facts .fact:first-child dd { font-size:1.15rem; line-height:1.45; }
.stats { display:flex; flex-wrap:wrap; gap:0.6rem; margin:1rem 0; }
.stat { border:1px solid var(--line); border-radius:10px; padding:0.45rem 0.8rem; text-decoration:none; color:var(--ink); font-size:0.9rem; }
.stat b { font-size:1.1rem; margin-right:0.2rem; }
.callout { background:var(--warn-soft); border-radius:10px; padding:0.7rem 0.9rem; margin:1rem 0; }
.how { color:var(--soft); font-size:0.92rem; margin:1rem 0 0; padding-left:1.2rem; }
li.task { list-style:none; margin-left:-1.2rem; }
li.task::before { content:'\2610'; margin-right:0.5rem; color:var(--soft); }
li.task.done::before { content:'\2611'; color:var(--ok); }
.table { overflow:auto; }
table { border-collapse:collapse; font-size:0.92rem; }
th, td { text-align:left; padding:0.4rem 0.75rem; border-bottom:1px solid var(--line); vertical-align:top; }
blockquote { margin:0.8rem 0; padding-left:1rem; border-left:3px solid var(--line); color:var(--soft); }
.fb { margin-top:0.9rem; padding-top:0.7rem; border-top:1px dashed var(--line); font-size:0.9rem; }
.fb summary { cursor:pointer; color:var(--soft); width:fit-content; }
.fb[open] summary { color:var(--ink); }
.fb textarea { display:block; width:100%; max-width:46rem; min-height:4.5rem; margin-top:0.6rem; padding:0.6rem 0.7rem; font:inherit; color:inherit; background:var(--bg); border:1px solid var(--line); border-radius:8px; resize:vertical; }
.fb label { display:inline-flex; align-items:center; gap:0.4rem; margin-top:0.6rem; }
.bar { position:fixed; left:0; right:0; bottom:0; background:var(--panel); border-top:1px solid var(--line); padding:0.7rem 1.25rem; }
.bar .row { max-width:78rem; margin:0 auto; display:flex; flex-wrap:wrap; align-items:center; gap:0.9rem; }
.bar .state { flex:1; min-width:12rem; font-size:0.9rem; color:var(--soft); }
button { font:inherit; font-weight:600; border-radius:8px; padding:0.5rem 0.95rem; cursor:pointer; border:1px solid var(--line); background:var(--panel); color:var(--ink); }
button.primary { background:var(--accent); border-color:var(--accent); color:var(--bg); }
#out { display:none; width:100%; max-width:78rem; margin:0.7rem auto 0; min-height:7rem; padding:0.6rem 0.7rem; font:0.85rem ui-monospace, SFMono-Regular, Menlo, monospace; color:inherit; background:var(--bg); border:1px solid var(--line); border-radius:8px; }
:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
@media (max-width: 860px) { .layout { display:block; } nav { position:static; height:auto; border-right:0; border-bottom:1px solid var(--line); padding-bottom:1rem; } nav ul ul { display:none; } main { padding:1.25rem 1rem 9rem; } .item dl > div { grid-template-columns:1fr; gap:0.1rem; } }
@media print { nav, .bar, .fb { display:none; } .layout { display:block; } }
</style>
</head>
<body>
<div class="layout">
<nav aria-label="Plan sections">
<p class="file">%FILE%<br>version %VERSION%</p>
<ul>%NAV%</ul>
</nav>
<main>
<div class="top">
<h1>%TITLE%</h1>
<p><span class="pill">plan for review</span><span class="pill">status: %STATUS%</span>Nothing is built until you approve this plan.</p>
</div>
%MAIN%
</main>
</div>
<div class="bar">
<div class="row">
<span class="state" id="state"></span>
<button id="clear" type="button">Clear my notes</button>
<button id="copy" class="primary" type="button"></button>
</div>
<textarea id="out" readonly aria-label="Your review, ready to paste to the agent"></textarea>
</div>
<script>
const DATA = %DATA%;
const KEY = 'pilot-plan:' + DATA.file + ':' + DATA.version;
let notes = {};
try { notes = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(notes)); } catch (e) {} };
const byId = Object.fromEntries(DATA.items.map(i => [i.id, i]));
const active = id => notes[id] && (notes[id].change || (notes[id].note || '').trim());

document.querySelectorAll('.reviewable').forEach(el => {
  const id = el.dataset.id, isChoice = el.dataset.kind === 'choice';
  const box = document.createElement('details');
  box.className = 'fb';
  box.innerHTML = '<summary>' + (isChoice ? 'Comment or change this choice' : 'Comment') + '</summary>'
    + (isChoice ? '<label><input type="checkbox"> I want this changed</label>' : '')
    + '<textarea placeholder="' + (isChoice ? 'What you want instead, or what you want to know' : 'A question, a correction, or a concern') + '"></textarea>';
  el.appendChild(box);
  const area = box.querySelector('textarea'), check = box.querySelector('input');
  const mine = notes[id] || {};
  area.value = mine.note || '';
  if (check) check.checked = !!mine.change;
  if (active(id)) box.open = true;
  const update = () => {
    notes[id] = { note: area.value, change: check ? check.checked : false };
    save(); paint();
  };
  area.addEventListener('input', update);
  if (check) check.addEventListener('change', update);
});

function review() {
  const lines = DATA.items.filter(i => active(i.id)).map(i => {
    const n = notes[i.id], label = /^[A-Z]{1,2}\d+$/.test(i.id) ? i.id + ' (' + i.title + ')' : i.title;
    return '- ' + label + ': ' + (n.change ? 'CHANGE. ' : '') + (n.note || '').trim().replace(/\s*\n\s*/g, ' ');
  });
  const head = DATA.file + ' (version ' + DATA.version + ')';
  return lines.length ? 'Plan review: ' + head + '\n\n' + lines.join('\n') : 'Plan approved: ' + head;
}

function paint() {
  const count = DATA.items.filter(i => active(i.id)).length;
  document.getElementById('state').textContent = count
    ? count + ' item' + (count === 1 ? '' : 's') + ' with notes. Paste them to the agent to discuss or change the plan.'
    : 'No notes yet. Copy the approval when the plan is right.';
  document.getElementById('copy').textContent = count ? 'Copy review (' + count + ')' : 'Copy approval';
  document.querySelectorAll('.reviewable').forEach(el => el.classList.toggle('changed', !!active(el.dataset.id)));
  document.querySelectorAll('nav a').forEach(a => a.classList.toggle('noted', !!active(a.getAttribute('href').slice(1))));
}

document.getElementById('copy').addEventListener('click', async e => {
  const text = review(), out = document.getElementById('out');
  out.value = text; out.style.display = 'block';
  let ok = false;
  try { await navigator.clipboard.writeText(text); ok = true; } catch (err) { out.select(); try { ok = document.execCommand('copy'); } catch (err2) {} }
  const label = e.target.textContent;
  e.target.textContent = ok ? 'Copied. Paste it to the agent' : 'Select the text below and copy it';
  setTimeout(() => { e.target.textContent = label; }, 2500);
});
document.getElementById('clear').addEventListener('click', () => {
  notes = {}; save();
  document.querySelectorAll('.fb').forEach(b => { b.open = false; b.querySelector('textarea').value = ''; const c = b.querySelector('input'); if (c) c.checked = false; });
  document.getElementById('out').style.display = 'none';
  paint();
});

const links = [...document.querySelectorAll('nav a')];
const spy = new IntersectionObserver(entries => entries.forEach(en => {
  if (!en.isIntersecting) return;
  links.forEach(a => a.classList.toggle('here', a.getAttribute('href') === '#' + en.target.id));
}), { rootMargin: '-10% 0px -75% 0px' });
document.querySelectorAll('main [id]').forEach(el => spy.observe(el));
paint();
</script>
</body>
</html>
"""


def main(argv):
    out_dir, paths = ".pilot/plan", []
    args = iter(argv)
    for arg in args:
        if arg == "--out":
            out_dir = next(args, out_dir)
        elif arg in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            paths.append(arg)
    if not paths:
        print(__doc__, file=sys.stderr)
        return 2
    os.makedirs(out_dir, exist_ok=True)
    for path in paths:
        if not os.path.isfile(path):
            print("no such work file: %s" % path, file=sys.stderr)
            return 1
        work = parse(path)
        if not work["sections"].get("plan", "").strip():
            print("%s has no Plan section to review" % path, file=sys.stderr)
            return 1
        target = os.path.join(out_dir, os.path.splitext(os.path.basename(path))[0] + ".html")
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(render(work, out_dir))
        print("%s version %s -> %s" % (path, work["version"], os.path.abspath(target)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
