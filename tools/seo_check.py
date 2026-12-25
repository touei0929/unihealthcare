# -*- coding: utf-8 -*-
"""
검색 최적화 점검기 — 배포(push) 전에 실행합니다.

    python tools/seo_check.py

제목 · 설명 중복, canonical, H1, 제목 계층, 이미지 alt, 내부 링크와 앵커,
JSON-LD 문법, 사이트맵 누락을 확인합니다. 문제가 있으면 종료 코드 1 을 돌려줍니다.
"""

import glob
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://unihc.kr/"


class Page(HTMLParser):
    def __init__(self, src):
        super().__init__()
        self.title, self.meta, self.canonical = "", {}, []
        self.heads, self.links, self.ids, self.imgs, self.ld = [], [], [], [], []
        self._in = None
        self.feed(src)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.append(a["id"])
        if tag == "title":
            self._in = "title"
        elif tag == "meta":
            self.meta[a.get("name") or a.get("property") or ""] = a.get("content", "")
        elif tag == "link":
            if a.get("rel") == "canonical":
                self.canonical.append(a.get("href"))
            elif a.get("rel") in ("icon", "stylesheet"):
                self.links.append(a.get("href", ""))
        elif re.fullmatch(r"h[1-6]", tag):
            self.heads.append(int(tag[1]))
        elif tag == "a":
            self.links.append(a.get("href", ""))
        elif tag == "img":
            self.imgs.append(a)
            self.links.append(a.get("src", ""))
        elif tag == "script":
            if a.get("type") == "application/ld+json":
                self._in = "ld"
                self.ld.append("")
            elif a.get("src"):
                self.links.append(a["src"])

    def handle_endtag(self, tag):
        if tag in ("title", "script"):
            self._in = None

    def handle_data(self, data):
        if self._in == "title":
            self.title += data
        elif self._in == "ld":
            self.ld[-1] += data


def check():
    errors = []
    pages = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        with open(path, encoding="utf-8") as f:
            pages[os.path.basename(path)] = Page(f.read())
    with open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8") as f:
        sitemap = re.findall(r"<loc>(.*?)</loc>", f.read())

    seen = {}
    linked = set()
    public = [n for n, p in pages.items() if "noindex" not in p.meta.get("robots", "")]
    for name, p in pages.items():
        def err(msg):
            errors.append("%s: %s" % (name, msg))

        for key, value in (("제목", p.title), ("설명", p.meta.get("description", ""))):
            if not value:
                err("%s 없음" % key)
            elif (key, value) in seen:
                err("%s 중복 — %s" % (key, seen[key, value]))
            seen[key, value] = name

        if p.heads.count(1) != 1:
            err("H1 이 %d개" % p.heads.count(1))
        for a, b in zip(p.heads, p.heads[1:]):
            if b > a + 1:
                err("제목 단계 건너뜀 h%d → h%d" % (a, b))
        if len(p.ids) != len(set(p.ids)):
            err("id 중복")
        for img in p.imgs:
            if "alt" not in img:
                err("alt 누락 %s" % img.get("src"))

        for link in p.links:
            if re.match(r"(https?:|tel:|mailto:)", link):
                continue
            target, _, anchor = link.partition("#")
            target = target or name
            if name == "404.html" and target == "/":
                target = "index.html"
            linked.add(target)
            if not os.path.isfile(os.path.join(ROOT, target)):
                err("깨진 링크 %s" % link)
            elif anchor and target in pages and anchor not in pages[target].ids:
                err("없는 앵커 %s" % link)

        if name not in public:
            continue
        url = SITE if name == "index.html" else SITE + name
        if p.canonical != [url]:
            err("canonical 오류 %s" % p.canonical)
        if url not in sitemap:
            err("사이트맵 누락")
        for key in ("og:title", "og:description", "og:url", "og:image", "og:type", "twitter:card"):
            if not p.meta.get(key):
                err("%s 없음" % key)
        if len(p.ld) != 1:
            err("JSON-LD 가 %d개" % len(p.ld))
        for block in p.ld:
            try:
                graph = json.loads(block)["@graph"]
            except (ValueError, KeyError) as e:
                err("JSON-LD 문법 오류 %s" % e)
                continue
            ids = [n["@id"] for n in graph]
            if len(ids) != len(set(ids)):
                err("JSON-LD @id 중복")

    for name in public:
        if name != "index.html" and name not in linked:
            errors.append("%s: 어디에서도 연결되지 않은 페이지" % name)
    for url in sitemap:
        if (url[len(SITE):] or "index.html") not in public:
            errors.append("sitemap.xml: 없는 페이지 %s" % url)
    return len(pages), errors


def main():
    count, errors = check()
    for e in errors:
        print("  [오류] " + e)
    print("점검 완료 — %d개 페이지 / 오류 %d건" % (count, len(errors)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
