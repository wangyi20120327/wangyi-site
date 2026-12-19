# -*- coding: utf-8 -*-
"""从系统字体提取「王」「祎」字形轮廓，输出归一化到 BOX x BOX 的 SVG path。

用于替换模板里硬编码的 AKARU 字母字形（见 findings.md §6）。
"""
import json
import os
from fontTools.ttLib import TTCollection
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

FONT = r"C:\Windows\Fonts\msyhbd.ttc"   # 微软雅黑 Bold
BOX = 413                                # 与模板单字母 SVG 的高度一致
FILL = 0.92                              # 字形占盒子的比例

ttc = TTCollection(FONT)
font = ttc.fonts[0]
cmap = font.getBestCmap()
glyphs = font.getGlyphSet()
upm = font["head"].unitsPerEm

out = {}
for ch in "王祎":
    gname = cmap[ord(ch)]
    bp = BoundsPen(glyphs)
    glyphs[gname].draw(bp)
    xmin, ymin, xmax, ymax = bp.bounds
    w, h = xmax - xmin, ymax - ymin
    s = (BOX * FILL) / max(w, h)
    ox = (BOX - w * s) / 2 - xmin * s
    oy = (BOX - h * s) / 2 + ymax * s      # y 轴翻转后的平移
    pen = SVGPathPen(glyphs)
    glyphs[gname].draw(TransformPen(pen, (s, 0, 0, -s, ox, oy)))
    d = pen.getCommands()
    out[ch] = d
    print(f"{ch}: glyph={gname} bbox=({xmin},{ymin},{xmax},{ymax}) upm={upm} "
          f"scale={s:.4f} path长度={len(d)}")

dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "glyphs.json")
with open(dst, "w", encoding="utf-8") as f:
    json.dump({"box": BOX, "glyphs": out}, f, ensure_ascii=False)
print("已写入", dst)
