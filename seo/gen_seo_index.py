#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全站内链索引 + sitemap 生成器（幂等、去重）。"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://nenghuadianyuan888.github.io/"
START = "<!--AUTO-INDEX-START-->"
END = "<!--AUTO-INDEX-END-->"
LAST_MOD = "2026-12-26"


def pages():
    for p in sorted(ROOT.rglob("index.html")):
        rel = p.relative_to(ROOT).as_posix()
        if rel == "index.html" or rel.startswith(".github"):
            continue
        yield rel[: -len("index.html")], p


def title_of(p):
    try:
        h = p.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    t = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    for sep in ("_", "|"):
        if sep in t:
            t = t.split(sep)[0]
    t = t.split("-济南能华")[0].split("-能华")[0].strip()
    return t[:28]


def main():
    allitems = []
    for slug, p in pages():
        if slug and not slug.startswith("seo/"):
            allitems.append((slug, title_of(p) or slug.strip("/")))
    print("pages:", len(allitems))

    idx = ROOT / "index.html"
    html = idx.read_text(encoding="utf-8")
    bare = re.sub(re.escape(START) + r".*?" + re.escape(END), "", html, flags=re.S)
    have = set(re.findall(r'href="https://nenghuadianyuan888\.github\.io/([^"]*)"', bare))
    items = [(s, t) for s, t in allitems if s not in have]
    print("to add:", len(items))

    body = "".join(f'<li><a href="{BASE}{s}">{t}</a><span></span></li>' for s, t in items)
    block = f"{START}{body}{END}"
    if START in html and END in html:
        html = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, html, flags=re.S)
    else:
        i = html.rfind("</ul>")
        html = html[:i] + block + html[i:]
    idx.write_text(html, encoding="utf-8")
    print("index links:", html.count("<li><a"))

    urls = [BASE] + [BASE + s for s, _ in allitems]
    sm = "".join(
        "<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq><priority>%.1f</priority></url>"
        % (u, LAST_MOD, 0.9 if u == BASE else 0.7)
        for u in urls
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + sm + "\n</urlset>\n",
        encoding="utf-8",
    )
    print("sitemap urls:", len(urls))


if __name__ == "__main__":
    main()
