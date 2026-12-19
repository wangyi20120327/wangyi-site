# -*- coding: utf-8 -*-
"""合成首页 App 卡片封面：1920x1080，三张手机截图并排 + 品牌色渐变背景。

沿用 builder 命名规则：{id}-{w}x{h}.webp
"""
import os
from PIL import Image, ImageDraw, ImageFilter

BASE = r"C:\Users\111\Desktop\ruanjian\wangyi-site"
DST = os.path.join(BASE, "cdn.sanity.io", "images", "zvxprgaj", "production")

W, H = 1920, 1080
TARGET_H = 800
GAP = 70
RADIUS = 36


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


def make_cover(out_id, shots, c1, c2, shadow_alpha=95):
    canvas = gradient(W, H, c1, c2).convert("RGBA")
    imgs = []
    for f in shots:
        im = Image.open(os.path.join(DST, f)).convert("RGB")
        w = int(im.width * TARGET_H / im.height)
        imgs.append(rounded(im.resize((w, TARGET_H), Image.LANCZOS), RADIUS))

    total_w = sum(i.width for i in imgs) + GAP * (len(imgs) - 1)
    x0 = (W - total_w) // 2
    y0 = (H - TARGET_H) // 2

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    x = x0
    for im in imgs:
        sd.rounded_rectangle([x, y0 + 26, x + im.width, y0 + TARGET_H + 26],
                             RADIUS, fill=(0, 0, 0, shadow_alpha))
        x += im.width + GAP
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(30)))

    x = x0
    for im in imgs:
        canvas.paste(im, (x, y0), im)
        x += im.width + GAP

    out = canvas.convert("RGB")
    fn = f"{out_id}-{W}x{H}.webp"
    path = os.path.join(DST, fn)
    out.save(path, "WEBP", quality=88, method=6)
    print(f"  {fn}  {os.path.getsize(path)/1024:.0f} KB")


# Narvyn：亮蓝渐变 + 首页/详情/模拟器
make_cover("narvyn-cover",
           ["narvyn-shot-home-720x1280.webp",
            "narvyn-shot-detail-720x1280.webp",
            "narvyn-shot-emulator-720x1280.webp"],
           (36, 88, 216), (59, 111, 224))

# 拾册：墨玻璃深色 + 筛选/详情/书架
make_cover("shice-cover",
           ["shice-shot-1-filter-1080x2208.webp",
            "shice-shot-2-detail-1080x2208.webp",
            "shice-shot-3-shelf-1080x2208.webp"],
           (14, 15, 18), (36, 38, 44))
