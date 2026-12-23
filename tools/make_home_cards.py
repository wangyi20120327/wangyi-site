# -*- coding: utf-8 -*-
"""生成首页「功能卡片」横幅：1920x1080，三张手机截图并排 + 品牌色渐变背景。

沿用 tools/make_covers.py 的构图（首页精选项目用的就是这套），
但 id 用 narvyncard*/shicecard*，只给首页的项目列表用，
不改 App 详情页仍在用的 narvynfeat*/shicefeat*（1200x573）。

为什么改尺寸：项目卡片的图框是 1280/720（1.78），
1200x573（2.09）的横图放进去会被裁掉一半，只剩中间一条，
素材自带的深色底就变成「大黑边框」。1920x1080 与卡片同比例，不再裁切。

幂等：重复执行覆盖同名文件。
"""
import os
from PIL import Image, ImageDraw, ImageFilter

BASE = r"C:\Users\111\Desktop\ruanjian\wangyi-site"
DST = os.path.join(BASE, "cdn.sanity.io", "images", "zvxprgaj", "production")

W, H = 1920, 1080
TARGET_H = 800
GAP = 70
RADIUS = 36

# (输出 id, [截图], 背景色起, 背景色止)
JOBS = [
    ("narvyncard1", ["narvyn-shot-home-720x1280.webp",
                     "narvyn-shot-detail-720x1280.webp",
                     "narvyn-shot-downloads-720x1280.webp"],
     (36, 88, 216), (59, 111, 224)),
    ("narvyncard2", ["narvyn-shot-downloads-720x1280.webp",
                     "narvyn-shot-resource-720x1280.webp",
                     "narvyn-shot-emulator-720x1280.webp"],
     (36, 88, 216), (59, 111, 224)),
    ("narvyncard3", ["narvyn-shot-emulator-720x1280.webp",
                     "narvyn-shot-settings-720x1280.webp",
                     "narvyn-shot-home-720x1280.webp"],
     (36, 88, 216), (59, 111, 224)),
    ("shicecard1", ["shice-shot-1-filter-1080x2208.webp",
                    "shice-shot-3-shelf-1080x2208.webp",
                    "shice-shot-6-preview-1080x2208.webp"],
     (14, 15, 18), (36, 38, 44)),
    ("shicecard2", ["shice-shot-2-detail-1080x2208.webp",
                    "shice-shot-4-download-1080x2208.webp",
                    "shice-shot-5-local-1080x2208.webp"],
     (14, 15, 18), (36, 38, 44)),
    ("shicecard3", ["shice-shot-4-download-1080x2208.webp",
                    "shice-shot-7-settings-1080x2208.webp",
                    "shice-shot-2-detail-1080x2208.webp"],
     (14, 15, 18), (36, 38, 44)),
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


for out_id, shots, c1, c2 in JOBS:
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
                             RADIUS, fill=(0, 0, 0, 95))
        x += im.width + GAP
    canvas = Image.alpha_composite(canvas, shadow.filter(ImageFilter.GaussianBlur(30)))

    x = x0
    for im in imgs:
        canvas.paste(im, (x, y0), im)
        x += im.width + GAP

    fn = f"{out_id}-{W}x{H}.webp"
    path = os.path.join(DST, fn)
    canvas.convert("RGB").save(path, "WEBP", quality=88, method=6)
    print(f"  {fn}  {os.path.getsize(path)/1024:.0f} KB")
