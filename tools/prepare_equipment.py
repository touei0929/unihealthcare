# -*- coding: utf-8 -*-
"""
PICTURES 폴더의 제품 자료를 사이트용 장비 사진으로 정리한다.

    python tools/prepare_equipment.py

하는 일
  1. PNG 제품 사진은 여백을 잘라내고
  2. Zybio 브로슈어(PDF)에서는 제품 부분만 오려내고
  3. i-SENS 제품 이미지는 이미 받아둔 파일을 쓰고
  4. 전부 흰 배경 4:3 (900x675) 으로 맞춰 assets/img/eq/ 에 저장한다.

카드가 한 줄로 늘어섰을 때 크기와 배경이 제각각이면 지저분해 보이므로
같은 규격으로 통일하는 것이 목적이다.
"""

import os
import sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "PICTURES")
OUT = os.path.join(ROOT, "assets", "img", "eq")

W, H = 900, 675          # 4:3
PAD = 0.06               # 캔버스 대비 여백
QUALITY = 86

# slug : (원본파일, 자르기상자 또는 None, 브랜드, 모델)
ITEMS = [
    ("sd-hba1c",      "SD바이오센서_HbA1c.png",            None, "SD바이오센서", "STANDARD f HbA1c"),
    ("sd-m10",        "SD바이오센서_M10.png",              None, "SD바이오센서", "M10"),
    ("sd-urine",      "SD바이오센서_Urine analyzer.png",   None, "SD바이오센서", "STANDARD f Urine"),
    ("sd-covid",      "SD바이오센서_covid래피드 키드.png",  None, "SD바이오센서", "STANDARD Q COVID-19 Ag"),
    ("sd-influenza",  "SD바이오센서_인플루엔자.png",        None, "SD바이오센서", "STANDARD Q Influenza A/B"),
    ("boditech-chemichroma", "바디텍메드_CHEMICHROMA.png",  None, "바디텍메드", "Chemichroma"),
    ("boditech-trias3",      "바디텍메드_TRIAS-3(호흡기검사).png", None, "바디텍메드", "ichroma TRIAS-3"),
    ("calth-rapid",   "캘스_레피드키트.png",               None, "캘스", "CALTH 신속진단 키트"),
    ("abbott-urometer", "애보트래피드진단_Urometer(요화학검사).jpg", None, "애보트래피드진단", "UROMETER"),
    ("beckman-au480",   "벡크만쿨터_AU480(생화학검사).jpg",   None, "벡크만쿨터", "AU480"),
    ("beckman-access2", "벡크만쿨터_Access2(면역검사).webp",  None, "벡크만쿨터", "Access 2"),
    ("roche-chemistry", "로슈진단_생화학.avif",              None, "로슈진단", "생화학 분석기"),
    ("roche-immuno",    "로슈진단_면역.avif",                None, "로슈진단", "면역 분석기"),
    ("abbott-chemistry","애보트_생화학.jpg",                 None, "애보트", "생화학 분석기"),
    ("abbott-immuno",   "애보트_면역.jpg",                   None, "애보트", "면역 분석기"),
    ("lab-automation",  "검사실자동화시스템.jpg",             None, "검사실 자동화", "자동화 시스템"),
]

# 브랜드 로고 : slug : (원본파일, 표기명)   — 사이트에 나올 순서대로
LOGOS = [
    ("beckman",  "브랜드로고_벡크만쿨터.png",   "벡크만쿨터"),
    ("roche",    "브랜드로고_로슈진단.webp",    "로슈진단"),
    ("sd",       "브랜드로고_SD바이오센서.jpeg", "SD바이오센서"),
    ("greiner",  "브랜드로고_그라이너.png",      "그라이너"),
    ("abbott",   "브랜드로고_애보트.png",        "애보트"),
    ("boditech", "브랜드로고_바디텍메드.png",    "바디텍메드"),
]
LOGO_BOX = (420, 150)

# PDF 에서 오려낼 것 : slug : (pdf, 쪽, dpi, 비율상자 L,T,R,B)
FROM_PDF = [
    ("zybio-z3crp",  "Zybio_CRP(Z3).pdf",          0, 200, (0.688, 0.545, 0.955, 0.965),
     "Zybio", "Z3 CRP"),
    ("zybio-exc420", "Zybio_화학검사(EXC420).pdf", 0, 200, (0.28, 0.44, 0.72, 0.80),
     "Zybio", "EXC420"),
]

# 이미 내려받아 둔 파일 (tools/fetch 로 받거나 수동으로 넣어 둔 것)
EXTRA = [
    ("isens-a1care",   "isens_a1care.jpg",   "i-SENS", "A1Care"),
    ("isens-ismart30", "isens_ismart30.jpg", "i-SENS", "i-smart 30"),
]


def flatten(im):
    """투명 PNG 는 흰 배경에 얹어서 색이 깨지지 않게 한다."""
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    return im.convert("RGB")


def trim(im, tol=14):
    """가장자리 배경색과 비슷한 테두리를 잘라낸다."""
    im = flatten(im)
    px = im.load()
    bg = px[1, 1]

    def same(c):
        return all(abs(c[i] - bg[i]) <= tol for i in range(3))

    w, h = im.size
    left, right, top, bot = 0, w - 1, 0, h - 1
    while left < right and all(same(px[left, y]) for y in range(0, h, 3)):
        left += 1
    while right > left and all(same(px[right, y]) for y in range(0, h, 3)):
        right -= 1
    while top < bot and all(same(px[x, top]) for x in range(0, w, 3)):
        top += 1
    while bot > top and all(same(px[x, bot]) for x in range(0, w, 3)):
        bot -= 1
    if right - left < 40 or bot - top < 40:
        return im
    return im.crop((left, top, right + 1, bot + 1))


def canvas(im):
    """흰 배경 4:3 캔버스 가운데에 올린다."""
    im = flatten(im)
    box_w, box_h = int(W * (1 - PAD * 2)), int(H * (1 - PAD * 2))
    r = min(box_w / im.width, box_h / im.height)
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    bg = Image.new("RGB", (W, H), (255, 255, 255))
    bg.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    return bg


def save(slug, im):
    p = os.path.join(OUT, slug + ".jpg")
    im.save(p, "JPEG", quality=QUALITY, optimize=True, progressive=True)
    return os.path.getsize(p) / 1024


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []

    for slug, name, _box, brand, model in ITEMS:
        p = os.path.join(SRC, name)
        if not os.path.exists(p):
            print("  없음   ", name); continue
        kb = save(slug, canvas(trim(Image.open(p))))
        rows.append((slug, brand, model, kb))

    try:
        import pymupdf
    except ImportError:
        pymupdf = None
        print("  PyMuPDF 없음 — Zybio 건너뜀")

    if pymupdf:
        for slug, name, pno, dpi, (l, t, r, b), brand, model in FROM_PDF:
            p = os.path.join(SRC, name)
            if not os.path.exists(p):
                print("  없음   ", name); continue
            pg = pymupdf.open(p)[pno]
            pix = pg.get_pixmap(dpi=dpi)
            im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            im = im.crop((int(pix.width * l), int(pix.height * t),
                          int(pix.width * r), int(pix.height * b)))
            kb = save(slug, canvas(trim(im, tol=18)))
            rows.append((slug, brand, model, kb))

    for slug, name, brand, model in EXTRA:
        p = os.path.join(SRC, name)
        if not os.path.exists(p):
            print("  대기   %-18s (%s 에 넣어주세요)" % (slug, os.path.join("PICTURES", name)))
            continue
        kb = save(slug, canvas(trim(Image.open(p))))
        rows.append((slug, brand, model, kb))

    print("\n%-22s %-16s %-26s %7s" % ("파일", "브랜드", "모델", "용량"))
    print("-" * 76)
    for slug, brand, model, kb in rows:
        print("%-22s %-16s %-26s %5.0fKB" % (slug + ".jpg", brand, model, kb))
    print("\n장비 %d개 — assets/img/eq/" % len(rows))

    # ---- 브랜드 로고 ----
    ldir = os.path.join(ROOT, "assets", "img", "brand")
    os.makedirs(ldir, exist_ok=True)
    print("\n%-20s %-16s %7s" % ("파일", "브랜드", "용량"))
    print("-" * 46)
    n = 0
    for slug, name, label in LOGOS:
        p = os.path.join(SRC, name)
        if not os.path.exists(p):
            print("  대기  %-16s" % label); continue
        im = trim(Image.open(p), tol=20)
        r = min(LOGO_BOX[0] / im.width, LOGO_BOX[1] / im.height, 1.0)
        im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
        f = os.path.join(ldir, slug + ".png")
        im.save(f, "PNG", optimize=True)
        n += 1
        print("%-20s %-16s %5.0fKB  (%dx%d)" %
              (slug + ".png", label, os.path.getsize(f) / 1024, im.width, im.height))
    print("\n로고 %d개 — assets/img/brand/" % n)


if __name__ == "__main__":
    main()
