# -*- coding: utf-8 -*-
"""为「功能亮点」列表生成横向图（1200x573，与模板 simple item 的 2.09 宽高比一致）。

单张竖屏截图 + 品牌色渐变背景，文字由页面 HTML 渲染，图里不放字。
"""
import os
from PIL import Image, ImageDraw, ImageFilter

BASE = r"C:\Users\111\Desktop\ruanjian\wangyi-site"
DST = os.path.join(BASE, "cdn.sanity.io", "images", "zvxprgaj", "production")

W, H = 1200, 573
SHOT_H = 470
RADIUS = 30

JOBS = [
    # (输出 id, 截图, 背景色起, 背景色止)
    ("narvynfeat1", "narvyn-shot-home-720x1280.webp",      (36, 88, 216), (59, 111, 224)),
    ("narvynfeat2", "narvyn-shot-downloads-720x1280.webp", (36, 88, 216), (59, 111, 224)),
    ("narvynfeat3", "narvyn-shot-emulator-720x1280.webp",  (36, 88, 216), (59, 111, 224)),
    ("shicefeat1",  "shice-shot-1-filter-1080x2208.webp",  (14, 15, 18),  (36, 38, 44)),
    ("shicefeat2",  "shice-shot-2-detail-1080x2208.webp",  (14, 15, 18),  (36, 38, 44)),
    ("shicefeat3",  "shice-shot-4-download-1080x2208.webp", (14, 15, 18), (36, 38, 44)),
]


def gradient(w, h, c1, c2):
    base = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(base)
    for i in range(w):
        t = i / (w - 1)
        d.line([(i, 0), (i, h)],
               fill=(int(c1[0] + (c2[0] - c1[0]) * t),
                     int(c1[1] + (c2[1] - c1[1]) * t),
                     int(c1[2] + (c2[2] - c1[2]) * t)))
    return base


def rounded(im, radius):
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, im.size[0] - 1, im.size[1] - 1], radius, fill=255)
    out = im.convert("RGBA")
    out.putalpha(mask)
    return out


for out_id, shot, c1, c2 in JOBS:
    canvas = gradient(W, H, c1, c2).convert("RGBA")
    im = Image.open(os.path.join(DST, shot)).convert("RGB")
    w = int(im.width * SHOT_H / im.height)
    im = rounded(im.resize((w, SHOT_H), Image.LANCZOS), RADIUS)

    x = (W - w) // 2
    y = (H - SHOT_H) // 2

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle(
        [x, y + 18, x + w, y + SHOT_H + 18], RADIUS, fill=(0, 0, 0, 110))
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(22)))
    canvas.paste(im, (x, y), im)

    fn = f"{out_id}-{W}x{H}.webp"
    path = os.path.join(DST, fn)
    canvas.convert("RGB").save(path, "WEBP", quality=88, method=6)
    print(f"  {fn}  {os.path.getsize(path)/1024:.0f} KB")
