#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
写真の軽量版（WebP・幅480/960）を生成する。build_site.py は生成済みファイルが
存在する場合のみ <picture>/<source srcset> で参照する（無ければ従来どおり JPEG のみ）。

  python3 build/make_webp.py          # 未生成・元画像より古いものだけ作る（冪等）

出力: docs/assets/photos/<cropped|web>/w/<元ファイル名の拡張子なし>-<幅>.webp
写真を追加・差し替えたら再実行してコミットすること。
"""
import os, glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIRS = [os.path.join(ROOT, "docs", "assets", "photos", d) for d in ("cropped", "web")]
WIDTHS = (480, 960)
QUALITY = 72

def main():
    made = 0
    for d in DIRS:
        out = os.path.join(d, "w")
        os.makedirs(out, exist_ok=True)
        for src in sorted(glob.glob(os.path.join(d, "*"))):
            if not src.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                continue
            stem = os.path.splitext(os.path.basename(src))[0]
            with Image.open(src) as im:
                im = im.convert("RGB")
                for w in WIDTHS:
                    dst = os.path.join(out, f"{stem}-{w}.webp")
                    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
                        continue
                    if im.width > w:
                        h = round(im.height * w / im.width)
                        im2 = im.resize((w, h), Image.LANCZOS)
                    else:
                        im2 = im
                    im2.save(dst, "WEBP", quality=QUALITY, method=6)
                    made += 1
    print(f"WebP生成: {made}ファイル")

if __name__ == "__main__":
    main()
