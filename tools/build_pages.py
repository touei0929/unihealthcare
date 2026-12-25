# -*- coding: utf-8 -*-
"""
검사 분야 상세 페이지 생성기.

    python tools/build_pages.py

하는 일
  1. tools/categories.py 의 내용으로 products-<slug>.html 12개를 만듭니다.
  2. index.html 과 products.html 의 카드 목록
     (<!-- PRODUCTS-GRID:START --> ~ END 사이) 을 다시 씁니다.
  3. tools/pages/*.txt 로 안내 글 페이지를 만듭니다. (새 글 쓰는 법: tools/pages/_template.txt)
  4. tools/seo.py 를 불러 검색용 정보와 sitemap.xml 을 갱신합니다.

헤더 · 푸터가 12개 페이지에서 어긋나지 않도록 하기 위한 것입니다.
전화번호나 메뉴를 바꿀 때는 아래 HEADER / FOOTER 를 고치고 다시 실행하세요.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from categories import CATEGORIES  # noqa: E402
import seo  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TEL = "010-4435-2108"
MAIN_TEL = "033-641-9761"
SITE = "https://unihc.kr"

LOGO_SVG = """<svg class="logo__mark" viewBox="96 84 320 336" fill="none" aria-hidden="true">
        <path d="M144 132V268C144 330 194 380 256 380C318 380 368 330 368 268V132" stroke="currentColor" stroke-width="48" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="256" cy="254" r="26" fill="currentColor"/>
      </svg>"""

NAV = [
    ("about.html", "회사소개"),
    ("change.html", "제도 개편"),
    ("index.html#depts", "진료과별 장비"),
    ("index.html#package", "의원 검사 구성"),
    ("products.html", "제품·시약"),
    ("index.html#adopt", "도입 안내"),
    ("index.html#contact", "상담 문의"),
]

# 카드가 보이는 순서. 이 slug 순서만 바꾸면 메인과 제품 페이지의
# 카드 배치가 함께 바뀝니다. (검사 항목 내용은 categories.py 에서 수정)
DISPLAY_ORDER = [
    "chemistry", "immunoassay", "hematology", "hba1c",
    "electrolytes", "bloodgas", "urinalysis", "hemostasis",
    "glucose", "poct", "rapid", "molecular",
]


# 상세 페이지 아래에 연결할 분야
RELATED = {
    "chemistry": ["electrolytes", "hba1c", "immunoassay"],
    "immunoassay": ["chemistry", "molecular", "poct"],
    "hematology": ["hemostasis", "chemistry", "poct"],
    "hba1c": ["glucose", "chemistry", "urinalysis"],
    "electrolytes": ["chemistry", "bloodgas"],
    "bloodgas": ["electrolytes", "poct"],
    "urinalysis": ["chemistry", "hba1c"],
    "hemostasis": ["hematology", "immunoassay"],
    "glucose": ["hba1c", "poct"],
    "poct": ["rapid", "glucose", "bloodgas"],
    "rapid": ["poct", "molecular"],
    "molecular": ["rapid", "immunoassay"],
}


def nav_html():
    out = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == "products.html" else ""
        out.append('      <a href="%s"%s>%s</a>' % (href, cur, label))
    return "\n".join(out)


HEADER = """<header class="header is-solid" id="header">
  <div class="wrap header__inner">
    <a class="logo" href="index.html" aria-label="유니헬스케어 홈">
      %s
      <span class="logo__text">
        <span class="logo__ko">유니헬스케어</span>
        <span class="logo__en">UNI HEALTHCARE</span>
      </span>
    </a>

    <nav class="gnb" id="gnb" aria-label="주 메뉴">
%s
    </nav>

    <div class="header__cta">
      <a class="btn btn--primary header__btn" href="index.html#contact">장비관련문의</a>
      <button class="navtoggle" id="navtoggle" type="button" aria-label="메뉴 열기" aria-expanded="false" aria-controls="gnb"><i></i></button>
    </div>
  </div>
</header>""" % (LOGO_SVG, nav_html())


FOOTER = """<footer class="footer">
  <div class="wrap">
    <div class="footer__top">
      <a class="logo" href="index.html">
        %s
        <span class="logo__text">
          <span class="logo__ko">유니헬스케어</span>
          <span class="logo__en">UNI HEALTHCARE</span>
        </span>
      </a>
      <nav class="footer__nav" aria-label="푸터 메뉴">
        <a href="about.html">회사소개</a>
        <a href="change.html">제도 개편</a>
        <a href="index.html#depts">진료과별 장비</a>
        <a href="products.html">제품 · 시약</a>
        <a href="services.html">공급 품목</a>
        <a href="gangwon.html">강원 지역 안내</a>
        <a href="faq.html">자주 묻는 질문</a>
        <a href="index.html#contact">상담 문의</a>
      </nav>
    </div>

    <div class="footer__info">
      <span>상호 (주)유니헬스케어</span>
      <span>대표 전규식</span>
      <span>사업자등록번호 226-81-47076</span>
    </div>
    <div class="footer__info" style="margin-top:4px;">
      <span>주소 강원특별자치도 강릉시 임영로 176번길 14 102호</span>
      <span>대표전화 %s</span>
      <span>장비 상담 %s</span>
    </div>

    <p class="footer__copy">© 2026 UNI HEALTHCARE Co., Ltd. All rights reserved.</p>
  </div>
</footer>

<a class="floating" href="tel:%s">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
    <path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.79 19.79 0 0 1 2.09 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.9.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>
  </svg>
  전화 상담
</a>""" % (LOGO_SVG, MAIN_TEL, TEL, TEL)


PAGE = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} — 유니헬스케어</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}/{file}">

<meta property="og:type" content="article">
<meta property="og:site_name" content="유니헬스케어">
<meta property="og:title" content="{ogtitle} — 유니헬스케어">
<meta property="og:description" content="{desc}">
<meta property="og:locale" content="ko_KR">

<link rel="icon" href="assets/img/logo-mark.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.css">
<!-- Pretendard 가 차단되는 환경을 위한 대체 폰트 -->
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;600;700&amp;display=swap" media="print" onload="this.media='all'">
<link rel="stylesheet" href="assets/css/style.css">
<link rel="stylesheet" href="assets/css/page.css">
</head>

<body>

<a class="skip" href="#main">본문 바로가기</a>

<!-- 이 파일은 tools/build_pages.py 가 생성합니다. 직접 고치지 마시고
     {source} 를 수정한 뒤 다시 실행하세요. -->

{header}


<main id="main">

<section class="subhero">
  <div class="wrap">
    <nav class="crumb" aria-label="현재 위치">
      <a href="index.html">홈</a><span>/</span><a href="products.html">제품 · 진단시약</a><span>/</span>{ko}
    </nav>

    <p class="subhero__meta">검사 항목 {count} · 장비 선택 기준 {checkcount}</p>

    <h1>{h1}</h1>

    <p>{intro}</p>
  </div>
</section>


<section class="section">
  <div class="wrap">

{groups}

    <p class="muted reveal" style="margin-top:40px;line-height:1.8;">
      ※ 항목 구성은 일반적인 기준이며, 실제 측정 가능 항목은 장비와 시약에 따라 달라집니다.
      설명은 각 항목이 무엇을 보는 검사인지 이해를 돕기 위한 것으로, 진단 기준이나 판독 지침이 아닙니다.
    </p>

  </div>
</section>


<section class="section section--surface">
  <div class="wrap">

    <div class="reveal">
      <div class="srule" aria-hidden="true"></div>
      <h2 class="h-section">{ko} 장비를 고를 때<br>확인하는 것들.</h2>
    </div>

    <div class="checks reveal">
{checks}
    </div>

    <p class="depts__label related__label">함께 보는 검사 분야</p>
    <div class="chips">
{related}
    </div>

  </div>
</section>


<section class="cta">
  <div class="wrap cta__inner">
    <div>
      <h2>어떤 항목을<br>원내로 가져올지 추려드립니다.</h2>
      <p>{cta}</p>
    </div>
    <div class="cta__actions">
      <a class="btn btn--primary" href="tel:{tel}">전화 상담 {tel}</a>
      <a class="btn btn--onink" href="products.html">다른 검사 분야 보기</a>
    </div>
  </div>
</section>

</main>


{footer}

<script src="assets/js/main.js" defer></script>
</body>
</html>
"""


def groups_html(groups):
    blocks = []
    for ko, en, items in groups:
        rows = []
        for name, abbr, note in items:
            abbr_html = "<small>%s</small>" % abbr if abbr else ""
            rows.append(
                '        <div class="test"><b>%s %s</b><span>%s</span></div>'
                % (name, abbr_html, note)
            )
        blocks.append(
            '    <div class="tgroup reveal">\n'
            '      <div class="tgroup__head">\n'
            '        <h2>%s</h2><span>%s</span>\n'
            '      </div>\n'
            '      <div class="tests">\n%s\n      </div>\n'
            '    </div>' % (ko, en, "\n".join(rows))
        )
    return "\n\n".join(blocks)


def checks_html(checks):
    rows = []
    for i, (title, note) in enumerate(checks, 1):
        rows.append(
            '      <div class="check">\n'
            '        <b>%02d · %s</b>\n'
            '        <p>%s</p>\n'
            '      </div>' % (i, title, note)
        )
    return "\n".join(rows)


def related_html(slug):
    names = {c["slug"]: c["ko"] for c in CATEGORIES}
    links = [("products-%s.html" % s, names[s]) for s in RELATED[slug]]
    links.append(("services.html", "공급 품목과 서비스"))
    return "\n".join('      <a class="chip" href="%s">%s</a>' % link for link in links)


def build_article(path):
    """tools/pages/이름.txt → 이름.html

    파일 맨 위에 '키: 값' 줄을 적고, --- 아래에 본문 HTML 을 씁니다.
    """
    with open(path, encoding="utf-8") as f:
        head, body = f.read().split("\n---\n", 1)
    meta = dict(line.split(": ", 1) for line in head.splitlines() if ": " in line)
    name = os.path.splitext(os.path.basename(path))[0] + ".html"

    before, rest = PAGE.split('<main id="main">', 1)
    after = rest.split("</main>", 1)[1]
    page = before.format(
        title=meta["title"], desc=meta["desc"], ogtitle=meta["og"], site=SITE, file=name,
        source="tools/pages/" + os.path.basename(path),
        header=HEADER.replace(' aria-current="page"', ""),
    ) + '<main id="main">\n\n' + body.strip() + "\n\n</main>" + after.format(footer=FOOTER)

    if meta.get("noindex") == "yes":
        page = page.replace("<title>", '<meta name="robots" content="noindex">\n<base href="/">\n<title>', 1)
        page = re.sub(r'<link rel="canonical".*?\n', "", page)
    write(os.path.join(ROOT, name), page)
    print("  %s" % name)


def grid_html(indent="      "):
    by_slug = {c["slug"]: c for c in CATEGORIES}
    cards = []
    for slug in DISPLAY_ORDER:
        c = by_slug[slug]
        cards.append(
            '{i}<a class="product" href="products-{s}.html">\n'
            '{i}  <div class="product__media">'
            '<img src="assets/img/cat/{s}.jpg" alt="" width="900" height="600" loading="lazy"></div>\n'
            '{i}  <div class="product__body">\n'
            '{i}    <p class="product__en">{en}</p>\n'
            '{i}    <h3>{ko}</h3>\n'
            '{i}    <p>{card}</p>\n'
            '{i}    <span class="product__cta">자세히 보려면 클릭'
            ' <i class="ar" aria-hidden="true">↗</i></span>\n'
            '{i}  </div>\n'
            '{i}</a>'.format(i=indent, s=slug, en=c["en"], ko=c["ko"], card=c["card"])
        )
    return ('    <!-- PRODUCTS-GRID:START (tools/build_pages.py 가 생성합니다 — 직접 고치지 마세요) -->\n'
            '    <div class="products__grid reveal">\n\n'
            + "\n\n".join(cards)
            + '\n\n    </div>\n    <!-- PRODUCTS-GRID:END -->')


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def patch_grid(filename):
    path = os.path.join(ROOT, filename)
    with open(path, encoding="utf-8") as f:
        html = f.read()

    pattern = re.compile(
        r"[ \t]*<!-- PRODUCTS-GRID:START.*?PRODUCTS-GRID:END -->",
        re.S,
    )
    if not pattern.search(html):
        raise SystemExit("%s 에 PRODUCTS-GRID 마커가 없습니다." % filename)

    new = pattern.sub(lambda m: grid_html(), html, count=1)
    write(path, new)
    print("  patched  %s" % filename)


def main():
    print("상세 페이지 생성")
    for c in CATEGORIES:
        html = PAGE.format(
            title=c["title"],
            desc=c["desc"],
            site=SITE,
            file="products-%s.html" % c["slug"],
            h1=c.get("h1", c["ko"] + " 검사"),
            ogtitle=c.get("h1", c["ko"] + " 검사") + " 항목",
            source="tools/categories.py",
            related=related_html(c["slug"]),
            ko=c["ko"],
            en=c["en"],
            count=sum(len(items) for _, _, items in c["groups"]),
            checkcount=len(c["checks"]),
            intro=c["intro"],
            header=HEADER,
            footer=FOOTER,
            groups=groups_html(c["groups"]),
            checks=checks_html(c["checks"]),
            cta=c["cta"],
            tel=TEL,
        )
        name = "products-%s.html" % c["slug"]
        write(os.path.join(ROOT, name), html)
        n = sum(len(items) for _, _, items in c["groups"])
        print("  %-28s %2d개 항목" % (name, n))

    print("카드 목록 갱신")
    patch_grid("index.html")
    patch_grid("products.html")

    print("안내 글 생성")
    pages = os.path.join(ROOT, "tools", "pages")
    for filename in sorted(os.listdir(pages)):
        if filename.endswith(".txt") and not filename.startswith("_"):
            build_article(os.path.join(pages, filename))

    seo.main()

    total = sum(sum(len(i) for _, _, i in c["groups"]) for c in CATEGORIES)
    print("완료 — %d개 분야 / 검사 항목 %d개" % (len(CATEGORIES), total))


if __name__ == "__main__":
    main()
