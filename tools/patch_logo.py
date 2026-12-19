# -*- coding: utf-8 -*-
"""把模板里硬编码的 AKARU 五个字母换成「王祎」两个字形。

模板的字母动画写死了 5 个 <svg> 引用（HomeLetters / HomeLettersInterior / Letters），
所以**保持 5 个 svg 结构不变**：前 2 个换成王、祎字形（方形 viewBox），
后 3 个保留但用页面级 CSS 隐藏——动画的 5 个 ref 全部还在，不会报
"GSAP target null not found"，也不改任何动画逻辑。

字形来自 tools/glyphs.json（微软雅黑 Bold 提取，已归一化到 413x413）。

幂等：已替换过的（viewBox 含 413 413）不会重复处理。
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUXT = os.path.join(ROOT, "_nuxt")

with open(os.path.join(ROOT, "tools", "letters.json"), encoding="utf-8") as f:
    _L = json.load(f)["glyphs"]

# 品牌字 = WANGYI（6 个字母），但模板动画写死 5 个 <svg>，
# 所以前 4 个各放一个字母，第 5 个并排放 Y + I（一个 svg 里两个 path）。
WANG, YI = _L["W"], _L["YI"]
LETTERS = [_L["W"], _L["A"], _L["N"], _L["G"], _L["YI"]]
BOX = 413
# 视口高度取 400（不是 413）：页头 logo 的隐藏动画用 yPercent:110，
# 即「字形包围盒高度 × 1.1」把字形推出视口。王的包围盒是 y=33 h=348，
# 推出后顶边在 415 —— 若视口高 413 只剩 2 个单位余量，抗锯齿会漏出一条细线。
# 视口取 400 后余量 15（王）/ 34（祎），两个字形底部仍都在视口内（381 / 397）。
VB_H = 400
VB = f"0 0 {BOX} {VB_H}"


def vb_of(idx):
    """第 5 个 svg 放 Y+I 两个字母，视口宽加倍"""
    w = BOX * 2 if idx == 4 else BOX
    return f"0 0 {w} {VB_H}", w
XMLNS = 'xmlns="http://www.w3.org/2000/svg"'

# 站内链接强制整页跳转：这套静态镜像的客户端路由取不到目标页 _payload.json
# （Nuxt 只对应用清单里标记为预渲染的路由加载 payload，而清单里还是原站的法语路由），
# 导致站内点击跳转后页面空白。整页跳转每次都从服务器拿完整页面，最稳。
FULLPAGE_JS = (
    "<script>"
    "document.addEventListener('click',function(e){"
    "var a=e.target.closest&&e.target.closest('a[href]');"
    "if(!a)return;"
    "var h=a.getAttribute('href');"
    "if(!h||h.charAt(0)!=='/'||a.getAttribute('target')==='_blank')return;"
    "if(a.hasAttribute('download'))return;"
    "e.preventDefault();e.stopPropagation();window.location.href=h;"
    "},true);"
    "</script>"
)

HIDE_CSS = ""   # 5 个 svg 全部要用（品牌字 WANGYI），不再隐藏第 3-5 个

# 第 5 个 svg 放 Y+I 两个字母（视口 826x400，是别人的两倍宽），
# flex 等分宽度会把它压成一半高，所以让它占双倍宽度。
WIDE_CSS = (
    "<style>"
    ".Letters svg:nth-child(5),"
    ".HomeLetters svg:nth-child(5),"
    ".HomeLettersInterior svg:nth-child(5){width:200%!important}"
    "</style>"
)

log = []


def note(msg):
    log.append(msg)
    print("  " + msg)


# ============================================================ chunk 侧
def patch_home_letters(t):
    """Dm_wwX2o.js 的 HomeLetters（首页大标题）"""
    n = 0
    for idx, glyph, label in ((0, LETTERS[0], "W"), (1, LETTERS[1], "A"), (2, LETTERS[2], "N"), (3, LETTERS[3], "G"), (4, LETTERS[4], "YI")):
        pat = re.compile(
            r'g\("svg",\{ref_key:"letter%d",ref:(\w),width:"\d+",height:"\d+",'
            r'viewBox:"[^"]+",xmlns:"http://www\.w3\.org/2000/svg"\},'
            r'(\w)\[%d\]\|\|\(\w\[%d\]=\[e\("path",\{d:(?:"[^"]*"|`[^`]*`)\},null,-1\)\]\),512\)'
            % (idx + 1, idx, idx)
        )
        m = pat.search(t)
        if not m:
            continue
        if f'viewBox:"{vb_of(idx)[0]}"' in m.group(0):
            continue  # 已替换
        new = (f'g("svg",{{ref_key:"letter{idx+1}",ref:{m.group(1)},'
               f'width:"{vb_of(idx)[1]}",height:"{VB_H}",viewBox:"{vb_of(idx)[0]}",'
               f'xmlns:"http://www.w3.org/2000/svg"}},'
               f'{m.group(2)}[{idx}]||({m.group(2)}[{idx}]=[e("path",{{d:"{glyph}"}},null,-1)]),512)')
        t = t[:m.start()] + new + t[m.end():]
        n += 1
        note(f"HomeLetters letter{idx+1} -> {label}")
    return t, n


def patch_letters_interior(t):
    """C73z-ODR.js 的 HomeLettersInterior（页面加载 / 转场 logo）"""
    n = 0
    for idx, glyph, label in ((0, LETTERS[0], "W"), (1, LETTERS[1], "A"), (2, LETTERS[2], "N"), (3, LETTERS[3], "G"), (4, LETTERS[4], "YI")):
        pat = re.compile(
            r'Ae\("svg",\{ref_key:"letter%d",ref:(\w),width:"\d+",height:"\d+",'
            r'viewBox:"[^"]+",fill:"none",xmlns:"http://www\.w3\.org/2000/svg"\},'
            r'(\w)\[%d\]\|\|\(\w\[%d\]=\[we\("path",\{d:"[^"]*",fill:"#F1EFEB"\},null,-1\)'
            r'(?:,we\("path",\{d:"[^"]*",fill:"#F1EFEB"\},null,-1\))?\]\),512\)'
            % (idx + 1, idx, idx)
        )
        m = pat.search(t)
        if not m:
            continue
        if f'viewBox:"{vb_of(idx)[0]}"' in m.group(0):
            continue
        new = (f'Ae("svg",{{ref_key:"letter{idx+1}",ref:{m.group(1)},'
               f'width:"{BOX}",height:"{VB_H}",viewBox:"{VB}",fill:"none",'
               f'xmlns:"http://www.w3.org/2000/svg"}},'
               f'{m.group(2)}[{idx}]||({m.group(2)}[{idx}]='
               f'[we("path",{{d:"{glyph}",fill:"#F1EFEB"}},null,-1)]),512)')
        t = t[:m.start()] + new + t[m.end():]
        n += 1
        note(f"HomeLettersInterior letter{idx+1} -> {label}")
    return t, n


def patch_letters(t):
    """C73z-ODR.js 的 Letters（页头 / 导航 / 页脚 logo）"""
    n = 0
    # 1) 属性变量：tW / nW 改成方形
    for var, letter in (("tW", 1), ("nW", 2)):
        old = re.search(r'\b' + var + r'=\{ref:"letter%d",width:"\d+",height:"\d+",viewBox:"[^"]+",'
                        r'xmlns:"http://www\.w3\.org/2000/svg"\}' % letter, t)
        if not old:
            continue
        if f'viewBox:"{VB}"' in old.group(0):
            continue
        new = (f'{var}={{ref:"letter{letter}",width:"{BOX}",height:"{BOX}",'
               f'viewBox:"{VB}",xmlns:"http://www.w3.org/2000/svg"}}')
        t = t[:old.start()] + new + t[old.end():]
        n += 1
        note(f"Letters {var} -> 方形 viewBox")
    # 2) 前两个 path 换成字形
    for var, idx, glyph, label in (("tW", 0, WANG, "王"), ("nW", 1, YI, "祎")):
        pat = re.compile(
            r'Ae\("svg",' + var + r',(\w)\[%d\]\|\|\(\w\[%d\]=\[we\("path",\{d:"[^"]*"\},null,-1\)\]\),512\)'
            % (idx, idx)
        )
        m = pat.search(t)
        if not m:
            continue
        if f'd:"{glyph[:40]}"' in m.group(0):
            continue
        new = (f'Ae("svg",{var},{m.group(1)}[{idx}]||({m.group(1)}[{idx}]='
               f'[we("path",{{d:"{glyph}"}},null,-1)]),512)')
        t = t[:m.start()] + new + t[m.end():]
        n += 1
        note(f"Letters {var} path -> {label}")
    return t, n


# ============================================================ HTML 侧
SVG_RE = re.compile(r'<svg\b[^>]*>.*?</svg>', re.S)
CONTAINER_RE = re.compile(r'class="(Letters[^"]*|HomeLetters|HomeLettersInterior)"')


def patch_html(h):
    """把 SSR HTML 里每个字母容器的前两个 <svg> 换成字形"""
    n = 0
    # 倒序处理：替换会改变字符串长度，正序会让后面容器的偏移失效
    for cm in reversed(list(CONTAINER_RE.finditer(h))):
        start = cm.end()
        nxt = CONTAINER_RE.search(h, start)
        end = nxt.start() if nxt else start + 6000
        seg = h[start:end]
        svgs = list(SVG_RE.finditer(seg))
        if len(svgs) < 2:
            continue
        out = seg
        # 从后往前替换，避免偏移
        for idx, glyph, label in ((4, LETTERS[4], "YI"), (3, LETTERS[3], "G"), (2, LETTERS[2], "N"), (1, LETTERS[1], "A"), (0, LETTERS[0], "W")):
            m = svgs[idx]
            old = m.group(0)
            if f'viewBox="{vb_of(idx)[0]}"' in old:
                continue
            # 保留原 path 上的其它属性（如 fill）
            p = re.search(r'<path\b([^>]*)>', old, re.S)
            attrs = p.group(1) if p else ""
            attrs = re.sub(r'\s*d="[^"]*"', "", attrs)
            attrs = re.sub(r'\s*data-v-[\w-]+=""', "", attrs)
            attrs = attrs.strip()
            attr_str = (" " + attrs) if attrs else ""
            # 保留 <svg> 上的其它属性（fill/xmlns/data-v）
            sa = re.match(r'<svg\b([^>]*)>', old, re.S).group(1)
            sa = re.sub(r'\s*width="[^"]*"', "", sa)
            sa = re.sub(r'\s*height="[^"]*"', "", sa)
            sa = re.sub(r'\s*viewBox="[^"]*"', "", sa)
            sa = sa.strip()
            new = (f'<svg width="{vb_of(idx)[1]}" height="{VB_H}" viewBox="{vb_of(idx)[0]}" {sa}>'
                   f'<path d="{glyph}"{attr_str}></path></svg>')
            out = out[:m.start()] + new + out[m.end():]
            n += 1
            note(f"HTML {cm.group(1)[:34]:36s} 第{idx+1}个 -> {label}")
        h = h[:start] + out + h[end:]
    # 注入隐藏后 3 个字母的 CSS（幂等）
    if "svg:nth-child(n+3)" not in h:
        h = h.replace("</head>", HIDE_CSS + "</head>", 1)
        note("HTML 注入隐藏第 3-5 个字母的 CSS")
    # 注入第 5 个字母双倍宽（幂等）
    if "svg:nth-child(5){width:200%" not in h:
        h = h.replace("</head>", WIDE_CSS + "</head>", 1)
        note("HTML 注入第 5 个字母双倍宽 CSS")
    return h, n


def main():
    total = 0
    # ---- chunk
    for fname, fn in (("Dm_wwX2o.js", patch_home_letters),
                      ("C73z-ODR.js", patch_letters_interior),
                      ("C73z-ODR.js", patch_letters)):
        path = os.path.join(NUXT, fname)
        if not os.path.exists(path):
            print(f"[缺失] {fname}")
            continue
        src = open(path, encoding="utf-8").read()
        src2, n = fn(src)
        if n:
            open(path, "w", encoding="utf-8").write(src2)
            total += n
        print(f"{fname}: 改 {n} 处")

    # ---- HTML
    for rel in ("index.html", "about/index.html",
                "apps/narvyn/index.html", "apps/shice/index.html"):
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        h = open(path, encoding="utf-8").read()
        h2, n = patch_html(h)
        if n or h2 != h:
            open(path, "w", encoding="utf-8").write(h2)
        total += n
        print(f"{rel}: 改 {n} 处")

    print(f"\n== 标识替换完成：共 {total} 处 ==")


if __name__ == "__main__":
    main()
