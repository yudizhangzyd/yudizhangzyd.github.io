#!/usr/bin/env python3
"""Builds the static pages of the zyd blog.

Edit SITE / TOPICS / POSTS below, then run:  python3 build.py
- index.html, archive.html, tags.html, search.html are generated in full.
- Each post in posts/ keeps its own article; the build rewrites only the regions
  between <!--zyd:NAME--> and <!--/zyd:NAME--> markers (header, eyebrow, tags, nav, footer).
- posts.js (the search index) is regenerated.
"""
import html, json, re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent

SITE = {
    "scholar": "https://scholar.google.com/citations?hl=en&user=EMOt1hIAAAAJ&view_op=list_works&sortby=pubdate",
    "year": 2026,
    "dek": "zyd · blog",
}
TOPICS = {  # color = a CSS colour variable in style.css
    "systems": {"label": "ML Systems", "color": "retrieval"},
    "llm": {"label": "LLMs", "color": "llm"},
}
POSTS = [  # newest first
    {"slug": "gpu-memory-for-llms", "title": "GPUs and GPU Memory for LLMs: What Every MLE Should Know",
     "date": "2026-12-30", "mins": 30, "tags": ["systems", "llm"],
     "summary": "Will the model fit, and how fast will it run? The GPU background behind both questions: the memory "
                "hierarchy, back-of-the-envelope memory math for training and inference, the KV cache, the roofline "
                "model, and which optimizations attack which bottleneck."},
]

e = html.escape
fmt = lambda d: date.fromisoformat(d).strftime("%b %-d, %Y")
color = lambda t: f"var(--{TOPICS[t]['color']})"
ZYD = '<span class="zyd{cls}"><i>z</i><i>y</i><i>d</i></span>'


def header(active, base):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == active else ""
        return f'<a href="{base}{href}"{cur}>{label}</a>'
    return f'''<header class="wide masthead">
  <a class="wordmark" href="{base}index.html" aria-label="zyd, home">{ZYD.format(cls="")}</a>
  <nav class="menu">{a("index.html", "Posts", "home")}{a("archive.html", "Archive", "archive")}{a("tags.html", "Tags", "tags")}{a("search.html", "Search", "search")}
    <a href="{SITE["scholar"]}" target="_blank" rel="noopener">Scholar ↗</a>
    <button class="theme" type="button" aria-label="Switch light or dark theme">◐</button></nav>
</header>'''


def footer(base):
    return f'''<footer class="wide foot"><span>{ZYD.format(cls=" sm")} · © {SITE["year"]}</span>
  <span><a href="{SITE["scholar"]}" target="_blank" rel="noopener">Google Scholar</a> · <a href="#">RSS</a></span></footer>'''


def chips(tags, base):
    return "".join(f'<a class="chip" href="{base}tags.html#{t}" style="--c:{color(t)}"><span class="dot"></span>{TOPICS[t]["label"]}</a>'
                   for t in tags)


def row(p, base=""):
    return f'''<li class="row">
  <span class="k">{fmt(p["date"])}</span>
  <div><h2><a href="{base}posts/{p["slug"]}.html">{e(p["title"])}</a></h2><p>{e(p["summary"])}</p>
    <div class="row-meta">{chips(p["tags"], base)}<span class="mono">{p["mins"]} min read</span>{zh_link(p, base + "posts/")}</div></div></li>'''


def zh_link(p, base):
    return f'<a class="lang" href="{base}{p["zh"]["slug"]}.html" lang="zh-CN">中文版</a>' if p.get("zh") else ""


def page(title, active, body, extra_head=""):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{e(SITE["dek"])}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="style.css">
<script src="site.js"></script>{extra_head}
</head>
<body>
{header(active, "")}
<main>
{body}
</main>
{footer("")}
</body>
</html>
'''


def arch_li(p, d):
    return (f'<li><time>{d}</time><a href="posts/{p["slug"]}.html">{e(p["title"])}</a>'
            f'<span class="mins">{p["mins"]} min</span></li>')


def build():
    # home
    body = f'''<section class="col list-page">
  <h1 class="page-title">Posts</h1>
  <ol class="posts">{"".join(row(p) for p in POSTS)}</ol>
</section>'''
    (ROOT / "index.html").write_text(page("zyd", "home", body))

    # archive
    years = {}
    for p in POSTS:
        years.setdefault(p["date"][:4], []).append(p)
    body = '<section class="col"><h1 class="page-title">Archive</h1>' + "".join(
        f'<h2 class="year">{y} · {len(ps)} post{"s" if len(ps) > 1 else ""}</h2><ul class="arch">'
        + "".join(arch_li(p, p["date"][5:]) for p in ps) + "</ul>"
        for y, ps in sorted(years.items(), reverse=True)) + "</section>"
    (ROOT / "archive.html").write_text(page("Archive · zyd", "archive", body))

    # tags
    blocks = []
    for k, t in TOPICS.items():
        ps = [p for p in POSTS if k in p["tags"]]
        blocks.append(f'<section class="tag-block" id="{k}" style="--c:{color(k)}"><h2 class="tag-name"><span class="dot"></span>'
                      f'{t["label"]}<span class="n">{len(ps)}</span></h2><ul class="arch">'
                      + "".join(arch_li(p, p["date"][:7]) for p in ps) + "</ul></section>")
    body = '<section class="col"><h1 class="page-title">Tags</h1>' + "".join(blocks) + "</section>"
    (ROOT / "tags.html").write_text(page("Tags · zyd", "tags", body))

    # search (filtering needs JS; posts.js is the index)
    body = '''<section class="col list-page"><h1 class="page-title">Search</h1>
  <div class="query"><label for="q">Search the posts</label>
    <div class="box"><span class="prompt">&gt;</span><input id="q" type="search" autocomplete="off" placeholder="try: KV cache, HBM, FlashAttention"></div></div>
  <ol class="posts" id="results"></ol><p class="empty" hidden></p>
</section>'''
    (ROOT / "search.html").write_text(page("Search · zyd", "search", body, '\n<script src="posts.js"></script>'))
    index = [{**p, "html": row(p), "tagLabels": [TOPICS[t]["label"] for t in p["tags"]] + ([p["zh"]["title"]] if p.get("zh") else [])} for p in POSTS]
    (ROOT / "posts.js").write_text("window.POSTS = " + json.dumps(index, ensure_ascii=False, indent=1) + ";\n")

    # post pages (and their translations): rewrite the marked regions
    n = 0
    for i, p in enumerate(POSTS):
        newer, older = (POSTS[i - 1] if i > 0 else None), (POSTS[i + 1] if i + 1 < len(POSTS) else None)
        nav = ""
        if newer or older:
            link = lambda q, lbl: f'<a href="{q["slug"]}.html"><small>{lbl}</small>{e(q["title"])}</a>' if q else "<span></span>"
            nav = f'<nav class="paginav" aria-label="More posts">{link(newer, "← Newer")}{link(older, "Older →")}</nav>'
        tags = '<ul class="post-tags">' + "".join(f"<li>{chips([t], '../')}</li>" for t in p["tags"]) + "</ul>"
        d = date.fromisoformat(p["date"])
        variants = [(p["slug"], f'<span>{fmt(p["date"])}</span><span>{p["mins"]} min read</span>'
                     + (f'<a class="lang" href="{p["zh"]["slug"]}.html" lang="zh-CN">中文版</a>' if p.get("zh") else ""), tags + nav)]
        if p.get("zh"):
            variants.append((p["zh"]["slug"], f'<span>{d.year}年{d.month}月{d.day}日</span><span>阅读约 {p["mins"]} 分钟</span>'
                             f'<a class="lang" href="{p["slug"]}.html" lang="en">English</a>', tags))
        for slug, meta, foot in variants:
            f = ROOT / "posts" / f"{slug}.html"
            s = f.read_text()
            regions = {
                "header": header("", "../"),
                "eyebrow": f'<div class="eyebrow"><a class="t" href="../index.html">Posts</a><span>/</span>{chips(p["tags"], "../")}{meta}</div>',
                "tags": foot,
                "footer": footer("../"),
            }
            for name, content in regions.items():
                pat = re.compile(rf"<!--zyd:{name}-->.*?<!--/zyd:{name}-->", re.S)
                if not pat.search(s):
                    raise SystemExit(f"{f.name}: missing <!--zyd:{name}--> marker")
                s = pat.sub(lambda _: f"<!--zyd:{name}-->{content}<!--/zyd:{name}-->", s)
            f.write_text(s)
            n += 1
    print(f"built {4 + n} pages")


if __name__ == "__main__":
    build()
