# -*- coding: utf-8 -*-
"""
SEO 공통 블록 생성기 — 모든 페이지의 <head> 에 들어가는 검색용 정보를 만듭니다.

    python tools/seo.py          (tools/build_pages.py 를 실행하면 자동으로 함께 돕니다)

하는 일
  1. 루트의 *.html 마다 SEO:START ~ SEO:END 블록을 다시 씁니다.
     og:url · og:image · Twitter Card · JSON-LD 가 여기 들어갑니다.
     title / description / og:title 은 각 페이지에 적힌 문구를 그대로 읽어서 씁니다.
  2. sitemap.xml 을 다시 만듭니다. (noindex 페이지는 제외)

회사 정보(전화 · 주소 · 영업시간)가 바뀌면 아래 COMPANY 를 고칩니다.
화면에 보이는 문구와 항상 같아야 합니다.
"""

import datetime
import glob
import html as htmllib
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://unihc.kr"
ORG_ID = SITE + "/#organization"
WEBSITE_ID = SITE + "/#website"
OG_IMAGE = SITE + "/assets/img/hero.jpg"

COMPANY = {
    "@type": "LocalBusiness",
    "@id": ORG_ID,
    "name": "유니헬스케어",
    "legalName": "(주)유니헬스케어",
    "alternateName": ["주식회사 유니헬스케어", "UNI HEALTHCARE"],
    "url": SITE + "/",
    "logo": SITE + "/assets/img/logo-mark.svg",
    "image": OG_IMAGE,
    "description": "강원특별자치도 강릉시에 있는 진단검사 장비 · 진단시약 · 검사실 소모품 유통판매 업체입니다.",
    "taxID": "226-81-47076",
    "telephone": "+82-33-641-9761",
    "address": {
        "@type": "PostalAddress",
        "addressCountry": "KR",
        "addressRegion": "강원특별자치도",
        "addressLocality": "강릉시",
        "streetAddress": "임영로 176번길 14 102호",
    },
    "contactPoint": {
        "@type": "ContactPoint",
        "contactType": "sales",
        "description": "진단검사 장비 · 시약 상담",
        "telephone": "+82-10-4435-2108",
        "availableLanguage": "ko",
    },
    "openingHoursSpecification": {
        "@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
        "opens": "09:00",
        "closes": "18:00",
    },
    "employee": {
        "@type": "Person",
        "@id": SITE + "/#representative",
        "name": "전규식",
        "jobTitle": "대표",
    },
    "areaServed": {"@type": "AdministrativeArea", "name": "강원특별자치도"},
}

# 서비스 정보를 함께 넣을 페이지: 파일 → [(서비스명, 설명)]
SERVICES = {
    "services.html": [
        ("진단검사 장비 유통판매", "병원 · 의원의 검사 항목과 월 검사량에 맞춘 진단검사 장비 구성과 공급"),
        ("진단검사 시약 유통판매", "검사 장비에 맞는 진단시약 공급"),
        ("검사실 소모품 유통판매", "혈액진공튜브, 니들 아답터 등 검사실 소모품 공급"),
    ],
}

PAGE_TYPES = {"about.html": "AboutPage", "products.html": "CollectionPage"}

BLOCK = re.compile(r"<!-- SEO:START.*?SEO:END -->\n*", re.S)


def text(fragment):
    """태그를 걷어낸 한 줄 텍스트."""
    fragment = re.sub(r"<br\s*/?>", " ", fragment)
    return " ".join(htmllib.unescape(re.sub(r"<[^>]+>", "", fragment)).split())


def find(pattern, src):
    m = re.search(pattern, src, re.S)
    return htmllib.unescape(m.group(1)) if m else ""


def url_of(name):
    return SITE + "/" if name == "index.html" else "%s/%s" % (SITE, name)


def is_noindex(src):
    return bool(re.search(r'<meta name="robots"[^>]*noindex', src))


def last_modified(name):
    """git 에 올라간 마지막 수정일. 고친 뒤 아직 커밋하지 않았으면 오늘 날짜."""
    today = datetime.date.today().isoformat()
    try:
        def git(*args):
            return subprocess.run(("git",) + args + ("--", name), cwd=ROOT, check=True,
                                  capture_output=True, text=True).stdout.strip()
        if git("status", "--porcelain"):
            return today
        return git("log", "-1", "--format=%cs") or today
    except Exception:
        return today


def breadcrumb(name, src):
    m = re.search(r'<nav class="crumb"[^>]*>(.*?)</nav>', src, re.S)
    if not m:
        return None
    items = []
    for part in m.group(1).split("<span>/</span>"):
        href = re.search(r'href="([^"]+)"', part)
        items.append({
            "@type": "ListItem",
            "position": len(items) + 1,
            "name": text(part),
            "item": url_of(href.group(1) if href else name),
        })
    return {"@type": "BreadcrumbList", "@id": url_of(name) + "#breadcrumb", "itemListElement": items}


def faq(src):
    """화면에 실제로 보이는 질문과 답만 읽습니다."""
    pairs = re.findall(r'<details class="faq__item"[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>', src, re.S)
    return [{"@type": "Question", "name": text(q),
             "acceptedAnswer": {"@type": "Answer", "text": text(a)}} for q, a in pairs]


def json_ld(name, src):
    url = url_of(name)
    page = {
        "@type": PAGE_TYPES.get(name, "WebPage"),
        "@id": url + "#webpage",
        "url": url,
        "name": find(r"<title>(.*?)</title>", src),
        "description": find(r'<meta name="description" content="(.*?)">', src),
        "inLanguage": "ko-KR",
        "isPartOf": {"@id": WEBSITE_ID},
        "about": {"@id": ORG_ID},
        "publisher": {"@id": ORG_ID},
        "dateModified": last_modified(name),
    }
    graph = [COMPANY, {
        "@type": "WebSite", "@id": WEBSITE_ID, "url": SITE + "/", "name": "유니헬스케어",
        "inLanguage": "ko-KR", "publisher": {"@id": ORG_ID},
    }, page]

    crumb = breadcrumb(name, src)
    if crumb:
        page["breadcrumb"] = {"@id": crumb["@id"]}
        graph.append(crumb)

    questions = faq(src)
    if questions:
        page["@type"] = [page["@type"], "FAQPage"]
        page["mainEntity"] = questions

    for i, (service, desc) in enumerate(SERVICES.get(name, []), 1):
        graph.append({
            "@type": "Service", "@id": "%s#service-%d" % (url, i), "name": service,
            "description": desc, "provider": {"@id": ORG_ID}, "areaServed": COMPANY["areaServed"],
        })
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    return data.replace("</", "<\\/")


def seo_block(name, src):
    """src 는 기존 SEO 블록을 걷어낸 HTML."""
    def esc(s):
        return htmllib.escape(s, quote=True)

    title = find(r'<meta property="og:title" content="(.*?)">', src)
    desc = find(r'<meta property="og:description" content="(.*?)">', src)
    lines = [
        "<!-- SEO:START (tools/seo.py 가 생성합니다 — 직접 고치지 마세요) -->",
        '<meta property="og:url" content="%s">' % url_of(name),
    ]
    if 'property="og:image"' not in src:
        lines.append('<meta property="og:image" content="%s">' % OG_IMAGE)
    lines += [
        '<meta property="og:image:width" content="1536">',
        '<meta property="og:image:height" content="864">',
        '<meta property="og:image:alt" content="유니헬스케어 — 진단검사 장비 · 시약 · 소모품">',
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % esc(title),
        '<meta name="twitter:description" content="%s">' % esc(desc),
        '<meta name="twitter:image" content="%s">' % OG_IMAGE,
        '<script type="application/ld+json">',
        json_ld(name, src),
        "</script>",
        "<!-- SEO:END -->",
    ]
    return "\n".join(lines) + "\n\n"


def main():
    print("SEO 블록 · 사이트맵 갱신")
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "*.html")))
    names.sort(key=lambda n: n != "index.html")
    urls = []
    for name in names:
        path = os.path.join(ROOT, name)
        with open(path, encoding="utf-8") as f:
            original = f.read()
        if is_noindex(original):
            continue
        src = BLOCK.sub("", original)
        anchor = '<link rel="icon"'
        if src.count(anchor) != 1:
            raise SystemExit("%s 에 %s 가 한 번 있어야 합니다." % (name, anchor))
        result = src.replace(anchor, seo_block(name, src) + anchor)
        if result != original:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(result)
        urls.append("  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n  </url>\n"
                    % (url_of(name), last_modified(name)))

    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + "".join(urls) + "</urlset>\n")
    print("  %d개 페이지" % len(urls))


if __name__ == "__main__":
    main()
