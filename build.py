#!/usr/bin/env python3
"""Build the static question-bank site from content/ into docs/.

    python3 build.py

Needs Python 3.8+ and pandoc. The generated docs/ folder is plain HTML, CSS
and JS: open docs/index.html locally, or serve it with GitHub Pages,
Cloudflare Pages, Netlify or any static host.
"""
import html
import json
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
OUT = ROOT / "docs"
ASSETS = ROOT / "site"            # css/js sources copied to docs/assets

SITE_TITLE = "Java Interview Question Bank"
SITE_TAGLINE = "Core Java, Spring Boot 3 & 4, Kafka/RabbitMQ/ActiveMQ/SQS/Solace messaging, Hibernate, SQL and Git interview questions with answers."
SEP = "QBSEPARATOR"


def front_matter(text):
    meta, body = {}, text
    m = re.match(r"^---\n(.*?)\n---\n?", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = text[m.end():]
    return meta, body


def slugify(s, used):
    base = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:70].strip("-") or "q"
    slug, n = base, 2
    while slug in used:
        slug, n = f"{base}-{n}", n + 1
    used.add(slug)
    return slug


def pandoc_html(markdown):
    return subprocess.run(["pandoc", "-f", "gfm", "-t", "html", "--wrap=none"],
                          input=markdown.encode(), capture_output=True, check=True).stdout.decode()


def text_of(fragment):
    t = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def load():
    cats = []
    for d in sorted(p for p in CONTENT.iterdir() if p.is_dir()):
        idx = d / "_index.md"
        meta, _ = front_matter(idx.read_text(encoding="utf-8")) if idx.exists() else ({}, "")
        cat = {"slug": d.name, "title": meta.get("title", d.name.replace("-", " ").title()),
               "order": int(meta.get("order", 99)), "description": meta.get("description", ""), "subs": []}
        for f in sorted(d.glob("*.md")):
            if f.name.startswith("_"):
                continue
            meta, body = front_matter(f.read_text(encoding="utf-8"))
            parts = re.split(r"^## +(.+?)\s*$", body, flags=re.M)
            qas = [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]
            if not qas:
                continue
            joined = f"\n\n{SEP}\n\n".join(a or "_No answer yet._" for _, a in qas)
            answers = re.split(rf"<p>{SEP}</p>", pandoc_html(joined))
            used = set()
            questions = []
            for (q, _), a in zip(qas, answers):
                a = re.sub(r"<!--.*?-->", "", a, flags=re.S).strip()
                questions.append({"q": q, "html": a, "id": slugify(q, used), "text": text_of(a)})
            cat["subs"].append({"slug": f.stem, "title": meta.get("title", f.stem.replace("-", " ").title()),
                                "order": int(meta.get("order", 99)), "questions": questions})
        cat["subs"].sort(key=lambda s: (s["order"], s["title"]))
        cats.append(cat)
    cats.sort(key=lambda c: (c["order"], c["title"]))
    return cats


# ------------------------------------------------------------------ templates

def e(s):
    return html.escape(s, quote=True)


def count(cat):
    return sum(len(s["questions"]) for s in cat["subs"])


def sidebar(cats, root, cur_cat=None, cur_sub=None):
    out = ['<nav class="sidebar" id="sidebar" aria-label="Topics"><div class="sidebar-inner">']
    for c in cats:
        open_ = " open" if c["slug"] == cur_cat else ""
        n = count(c)
        badge = f'<span class="count">{n}</span>' if n else '<span class="count soon">soon</span>'
        out.append(f'<details class="nav-cat"{open_}><summary>'
                   f'<a href="{root}{c["slug"]}/index.html" class="{"active" if c["slug"] == cur_cat and not cur_sub else ""}">'
                   f'{e(c["title"])}</a>{badge}</summary><ul>')
        for s in c["subs"]:
            active = ' class="active" aria-current="page"' if (c["slug"] == cur_cat and s["slug"] == cur_sub) else ""
            out.append(f'<li><a href="{root}{c["slug"]}/{s["slug"]}.html"{active}>{e(s["title"])}'
                       f'<span class="count">{len(s["questions"])}</span></a></li>')
        out.append("</ul></details>")
    out.append("</div></nav>")
    return "\n".join(out)


def page(cats, root, title, body, cur_cat=None, cur_sub=None, description=SITE_TAGLINE):
    full_title = f"{title} · {SITE_TITLE}" if title != SITE_TITLE else SITE_TITLE
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%232563eb'/%3E%3Ctext x='32' y='43' font-family='Arial' font-weight='700' font-size='30' text-anchor='middle' fill='white'%3EQ%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="{root}assets/style.css">
<script>try{{var t=localStorage.getItem('qb-theme');if(t)document.documentElement.dataset.theme=t;}}catch(e){{}}</script>
</head>
<body data-root="{root}">
<header class="topbar">
  <button class="icon-btn menu-btn" id="menuBtn" aria-label="Open topics" aria-controls="sidebar" aria-expanded="false">
    <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
  </button>
  <a class="brand" href="{root}index.html"><span class="logo">Q</span><span class="brand-text">{e(SITE_TITLE)}</span></a>
  <div class="search" role="search">
    <svg class="search-icon" viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2"/><path d="m20 20-3.5-3.5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    <input id="searchInput" type="search" placeholder="Search questions…  ( / )" autocomplete="off" aria-label="Search questions" aria-controls="searchResults">
    <div class="search-results" id="searchResults" role="listbox" hidden></div>
  </div>
  <button class="icon-btn" id="randomBtn" title="Random question" aria-label="Random question">
    <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M16 3h5v5M4 20 21 3M21 16v5h-5M15 15l6 6M4 4l5 5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
  </button>
  <button class="icon-btn" id="themeBtn" title="Toggle dark mode" aria-label="Toggle dark mode">
    <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg>
  </button>
</header>
<div class="layout">
{sidebar(cats, root, cur_cat, cur_sub)}
<main class="content" id="main">
{body}
</main>
</div>
<div class="scrim" id="scrim" hidden></div>
<script src="{root}assets/search-index.js"></script>
<script src="{root}assets/app.js"></script>
</body>
</html>
"""


def home(cats):
    total = sum(count(c) for c in cats)
    subs = sum(len(c["subs"]) for c in cats)
    cards = []
    for c in cats:
        n = count(c)
        chips = "".join(f'<a class="chip" href="{c["slug"]}/{s["slug"]}.html">{e(s["title"])} <b>{len(s["questions"])}</b></a>'
                        for s in c["subs"])
        meta = f"{n} questions · {len(c['subs'])} topics" if n else "Coming soon"
        cards.append(f'''<section class="card{' card-empty' if not n else ''}">
  <h2><a href="{c["slug"]}/index.html">{e(c["title"])}</a></h2>
  <p class="muted">{e(c["description"])}</p>
  <p class="card-meta">{meta}</p>
  <div class="chips">{chips}</div>
</section>''')
    body = f'''<section class="hero">
  <h1>{e(SITE_TITLE)}</h1>
  <p class="lead">{e(SITE_TAGLINE)} Answers are shown as you scroll; use <b>Hide all answers</b> on any topic to test yourself first.</p>
  <div class="stats"><div><b>{total}</b><span>questions</span></div><div><b>{subs}</b><span>topics</span></div><div><b>{len(cats)}</b><span>categories</span></div></div>
</section>
<div class="cards">{"".join(cards)}</div>'''
    return page(cats, "", SITE_TITLE, body)


def category_page(cats, c):
    if not c["subs"]:
        body = f'''<nav class="crumbs"><a href="../index.html">Home</a><span>/</span>{e(c["title"])}</nav>
<h1>{e(c["title"])}</h1><p class="lead">{e(c["description"])}</p>
<div class="empty"><h2>Questions coming soon</h2><p>This topic doesn't have any questions yet.</p></div>'''
        return page(cats, "../", c["title"], body, c["slug"], description=c["description"])
    blocks = []
    for s in c["subs"]:
        items = "".join(f'<li><a href="{s["slug"]}.html#{q["id"]}">{e(q["q"])}</a></li>' for q in s["questions"][:8])
        more = len(s["questions"]) - 8
        more_html = f'<a class="more" href="{s["slug"]}.html">All {len(s["questions"])} questions →</a>' if more > 0 else \
            f'<a class="more" href="{s["slug"]}.html">Open topic →</a>'
        blocks.append(f'''<section class="topic">
  <h2><a href="{s["slug"]}.html">{e(s["title"])}</a> <span class="count">{len(s["questions"])}</span></h2>
  <ol class="qlist">{items}</ol>{more_html}
</section>''')
    body = f'''<nav class="crumbs"><a href="../index.html">Home</a><span>/</span>{e(c["title"])}</nav>
<h1>{e(c["title"])}</h1>
<p class="lead">{e(c["description"])} <span class="muted">{count(c)} questions in {len(c["subs"])} topics.</span></p>
<div class="topics">{"".join(blocks)}</div>'''
    return page(cats, "../", c["title"], body, c["slug"], description=c["description"])


def sub_page(cats, c, s, prev_s, next_s):
    qs = []
    for i, q in enumerate(s["questions"], 1):
        qs.append(f'''<details class="qa" id="{q["id"]}" open>
  <summary><span class="qnum">Q{i}</span><span class="qtext">{e(q["q"])}</span><a class="anchor" href="#{q["id"]}" aria-label="Link to this question" title="Copy link">#</a></summary>
  <div class="answer">{q["html"]}</div>
</details>''')
    pager = '<nav class="pager">'
    if prev_s:
        pager += f'<a class="prev" href="{prev_s["slug"]}.html"><small>Previous</small>{e(prev_s["title"])}</a>'
    if next_s:
        pager += f'<a class="next" href="{next_s["slug"]}.html"><small>Next</small>{e(next_s["title"])}</a>'
    pager += "</nav>"
    body = f'''<nav class="crumbs"><a href="../index.html">Home</a><span>/</span><a href="index.html">{e(c["title"])}</a><span>/</span>{e(s["title"])}</nav>
<div class="page-head">
  <div><h1>{e(s["title"])}</h1><p class="muted">{len(s["questions"])} questions · {e(c["title"])}</p></div>
  <div class="toolbar">
    <input class="filter" id="filterInput" type="search" placeholder="Filter this page" aria-label="Filter questions on this page">
    <button class="btn" id="toggleAll" aria-pressed="true">Hide all answers</button>
  </div>
</div>
<div class="qas" id="qas">{"".join(qs)}</div>
<p class="no-match" id="noMatch" hidden>No questions on this page match your filter.</p>
{pager}'''
    return page(cats, "../", f'{s["title"]} – {c["title"]}', body, c["slug"], s["slug"],
                description=f'{len(s["questions"])} {s["title"]} interview questions with answers ({c["title"]}).')


def not_found(cats):
    body = '''<div class="empty"><h1>Page not found</h1><p>That page doesn't exist. Try searching above or go back to the <a href="./index.html">home page</a>.</p></div>'''
    return page(cats, "./", "Page not found", body)


def main():
    cats = load()
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    for f in ASSETS.iterdir():
        shutil.copy(f, OUT / "assets" / f.name)
    (OUT / ".nojekyll").write_text("")
    (OUT / "index.html").write_text(home(cats), encoding="utf-8")
    (OUT / "404.html").write_text(not_found(cats), encoding="utf-8")
    index = []
    for c in cats:
        d = OUT / c["slug"]
        d.mkdir()
        (d / "index.html").write_text(category_page(cats, c), encoding="utf-8")
        for i, s in enumerate(c["subs"]):
            prev_s = c["subs"][i - 1] if i > 0 else None
            next_s = c["subs"][i + 1] if i + 1 < len(c["subs"]) else None
            (d / f'{s["slug"]}.html').write_text(sub_page(cats, c, s, prev_s, next_s), encoding="utf-8")
            for q in s["questions"]:
                index.append({"q": q["q"], "u": f'{c["slug"]}/{s["slug"]}.html#{q["id"]}',
                              "c": f'{c["title"]} › {s["title"]}', "t": q["text"][:400]})
    (OUT / "assets" / "search-index.js").write_text(
        "window.QB_INDEX=" + json.dumps(index, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    total = sum(count(c) for c in cats)
    print(f"Built {total} questions, {sum(len(c['subs']) for c in cats)} topics, {len(cats)} categories -> {OUT}")


if __name__ == "__main__":
    main()
