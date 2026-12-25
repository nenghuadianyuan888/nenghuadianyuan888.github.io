#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全站内链索引 + sitemap 生成器（幂等）。

- 扫描仓库根目录下所有 */index.html 专题页
- 在首页 <ul class="grid"> 末尾插入全量内链（用 AUTO-INDEX 标记包裹，可重复执行）
- 生成覆盖全部页面的 sitemap.xml
"""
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
        slug = rel[: -len("index.html")]
        yield slug, p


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
    items = []
    for slug, p in pages():
        if not slug:
            continue
        items.append((slug, title_of(p) or slug.strip("/")))
    print("pages:", len(items))

    idx = ROOT / "index.html"
    html = idx.read_text(encoding="utf-8")
    body = "".join(f'<li><a href="{BASE}{s}">{t}</a><span></span></li>' for s, t in items)
    block = f"{START}{body}{END}"
    if START in html and END in html:
        html = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda m: block, html, flags=re.S)
    else:
        i = html.rfind("</ul>")
        html = html[:i] + block + html[i:]
    idx.write_text(html, encoding="utf-8")
    print("index links:", html.count("<li><a"))

    urls = [BASE]
    for slug, _ in items:
        urls.append(BASE + slug)
    sm = "".join(
        f"<url><loc>{u}</loc><lastmod>{LAST_MOD}</lastmod>"
        f"<changefreq>weekly</changefreq><priority>{0.9 if u == BASE else 0.7}</priority></url>"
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
