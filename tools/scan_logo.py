# -*- coding: utf-8 -*-
"""扫描 chunk 里所有 AKARU 字母字形 path，报告位置与所属 SVG 结构（dry run）。"""
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

NUXT = r"C:\Users\111\Desktop\ruanjian\wangyi-site\_nuxt"

# 5 个字母在各版本里的 path 起始特征
SIG = {
    "A1": r'M118\.058\s',
    "K":  r'M157\.6,1v178|M328\.951\s',
    "A2": r'M460\.716\s',
    "R":  r'M669\.651\s',
    "U":  r'M767\.488\s',
}
PAT = re.compile("|".join(f"(?P<{k}>{v})" for k, v in SIG.items()))

# path 元素（HTML 字符串形式 与 render 函数形式）
PATH_HTML = re.compile(r'<path\s+d="([^"]{20,})"([^>]*)>')
PATH_RENDER = re.compile(r'e\("path",\{d:"([^"]{20,})"([^}]*)\}|we\("path",\{d:"([^"]{20,})"([^}]*)\)')


def kind(d):
    m = PAT.search(d[:60])
    return m.lastgroup if m else None


for fn in sorted(os.listdir(NUXT)):
    if not fn.endswith(".js"):
        continue
    p = os.path.join(NUXT, fn)
    s = open(p, encoding="utf-8", errors="replace").read()
    hits = []
    for m in PATH_HTML.finditer(s):
        k = kind(m.group(1))
        if k:
            hits.append(("html", k, m.start(), m.group(2)[:60]))
    for m in PATH_RENDER.finditer(s):
        d = m.group(1) or m.group(3)
        k = kind(d)
        if k:
            hits.append(("render", k, m.start(), (m.group(2) or m.group(4) or "")[:60]))
    if hits:
        print(f"\n=== {fn}  ({len(s)} bytes)  命中 {len(hits)} ===")
        for form, k, pos, tail in hits:
            print(f"  [{form:6s}] {k:3s} @{pos:7d}  attrs={tail}")
