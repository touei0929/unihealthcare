# -*- coding: utf-8 -*-
"""
이미지 최적화.

    python tools/optimize_images.py

생성 모델이 내놓는 PNG 는 한 장에 1.5~1.8MB 라 웹에 그대로 쓰면 너무 무겁습니다.
화면에 필요한 크기로 줄이고 JPEG 로 다시 저장합니다. 원본 PNG 는 지우지 않고
assets/img/_src/ 로 옮겨 보관합니다.
"""

import os
import shutil
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "img")
SRC = os.path.join(IMG, "_src")

# 파일 경로(IMG 기준) : 최대 가로 폭
TARGETS = {
    "hero.png": 1920,
    "reagents.png": 1100,
    "tubes.png": 1100,
    "cat/package.png": 1600,
}
for name in ("chemistry immunoassay hematology hemostasis electrolytes bloodgas "
             "urinalysis hba1c glucose poct rapid molecular").split():
    TARGETS["cat/%s.png" % name] = 900

QUALITY = 82


def main():
    os.makedirs(SRC, exist_ok=True)
    total_before = total_after = 0

    for rel, max_w in sorted(TARGETS.items()):
        png = os.path.join(IMG, rel)
        if not os.path.exists(png):
            print("  건너뜀 (없음)  %s" % rel)
            continue

        before = os.path.getsize(png)
        im = Image.open(png).convert("RGB")
        if im.width > max_w:
            h = round(im.height * max_w / im.width)
            im = im.resize((max_w, h), Image.LANCZOS)

        jpg = os.path.splitext(png)[0] + ".jpg"
        im.save(jpg, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        after = os.path.getsize(jpg)

        keep = os.path.join(SRC, rel.replace("/", "_"))
        os.makedirs(os.path.dirname(keep) or SRC, exist_ok=True)
        shutil.move(png, keep)

        total_before += before
        total_after += after
        print("  %-24s %4dpx  %6.0fKB -> %5.0fKB" %
              (os.path.basename(jpg), im.width, before / 1024, after / 1024))

    if total_before:
        print("\n합계 %.1fMB -> %.1fMB  (%.0f%% 감소)" % (
            total_before / 1048576, total_after / 1048576,
            100 - total_after / total_before * 100))
    print("원본 PNG 는 assets/img/_src/ 에 보관했습니다.")


if __name__ == "__main__":
    main()
