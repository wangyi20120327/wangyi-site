# -*- coding: utf-8 -*-
"""「关于我」页构建：把镜像的 agence-web-lyon 页改造成王祎的个人介绍页。

区块取舍：
  保留骨架 + 换内容：AgencyHero / AgencyYears / AgencyFullscreen
  删除（别人的团队/奖项/客户）：AgencyTeam / AgencyAwards / AgencyClients
  ——AgencyPage 对这 6 个区块全是 v-if，payload 置 null + SSR 换成 <!----> 即可，
    不需要改 chunk（首页的奖项区块才需要条件渲染补丁）。

复用 build_home.py 的 helper（它只在 __main__ 下跑构建，import 无副作用）。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

from buildlib import (SRC, DST, load_payload, unshare, to_node, map_images,
                      make_lqip, remove_block, block_end, esc, IMG_DIR, blank_orphans)
import build_home as BH
from build_home import (BRAND, GITHUB, NAV, SOCIALS, ADDRESS, COPYRIGHT, LOCALES,
                        LOCALES_OLD, NAV_VIDEO, NAV_POSTER, OUR_OG, SOCIAL_OLD,
                        SOCIAL_URL_RE, sub_text, sub_in, sub_text_all, sub_text_full,
                        sub_node, sub_any, block_span, sub_re_in, items_of,
                        fix_nuxt_data_raw, nav_to, fix_socials_dom)

SRC_PAGE = os.path.join(SRC, "agence-web-lyon")
PAGE_KEY = "get-agency-fr"

SEO_TITLE = "关于我 · 王祎"
SEO_DESC = "王祎。日常用 AI 写代码（Vibe Coding），做了 Narvyn 和拾册两个安卓软件。"

HERO_H1 = "王祎 · Vibe Coding"
# title[0] 单独一行；title[1] + <small>big</small> + title[2] 一行；title[3] 一行
HERO_TITLE = ["我是王祎", "用 AI", "写代码", "两个安卓软件"]
HERO_BIG = "辅助"
HERO_TEXT = ("日常用 AI 写代码（Vibe Coding），做了两个自己真正在用的安卓软件。"
             "从想法到能用，AI 负责写，我负责想和验。")
HERO_BANNER = ["独立开发", "AI 协作", "持续迭代"] * 3
HERO_IMAGES = [
    ("narvyn-shot-home", 720, 1280, "Narvyn 首页"),
    ("shice-shot-1-filter", 1080, 2208, "拾册 筛选"),
    ("narvyn-shot-detail", 720, 1280, "Narvyn 详情"),
]

YEARS_SURTITLES = ["我用 AI 辅助写代码", "做了两个自己真正在用的安卓软件", " 2026"]
YEARS_TEXT = ("用 AI 写代码，把想法变成能用的软件。"
              "需求怎么拆、做成什么样、哪里不对，都是我来定；代码交给 AI 写。")
YEARS_LIST = [
    "做自己会用的东西。不做为了演示而做的功能，每个软件都是我自己每天在用的。",
    "把细节做到底。AI 写出来的代码，界面、动效、异常处理都要自己过一遍。",
    "持续迭代。软件一直在更新，问题发现了就修，功能该加就加。",
]
YEARS_IMAGES = [
    ("shice-shot-2-detail", 1080, 2208, "拾册 详情"),
    ("narvyn-shot-downloads", 720, 1280, "Narvyn 下载中心"),
]

IMAGE_FULL = ("shice-cover", 1920, 1080, "拾册 应用界面")
ABOUT_TITLE = ["王祎", "独立", "开发者"]

SPECIAL = {"Reactive", "ShallowReactive", "Ref", "ShallowRef", "EmptyRef",
           "EmptyShallowRef", "NuxtError", "Empty", "Set", "Map"}


def sub_node_global(html, old, new):
    """全局替换文本节点（>old<），不会误伤 class / 属性里的同名子串。

    build_home.sub_node 走 buildlib.sub_in，没给区间时直接返回 0，
    页面级（不带区间）的文本节点替换要用这个。
    """
    total = 0
    for o, v in ((old, new), (esc(old), esc(new))):
        pat = ">" + o + "<"
        c = html.count(pat)
        if c:
            html = html.replace(pat, ">" + v + "<")
            total += c
    return html, total


log = []


def note(msg):
    log.append(msg)
    print("  " + msg)


# ============================================================ devalue 辅助
def val(d, ref):
    if isinstance(ref, int):
        v = d[ref]
        if isinstance(v, list) and v and isinstance(v[0], str) and v[0] in {
                "Reactive", "ShallowReactive", "Ref", "ShallowRef", "EmptyRef",
                "EmptyShallowRef", "NuxtError", "Empty"}:
            return d[v[1]]
        return v
    return ref


def set_leaf(d, node, key, value):
    if not isinstance(node, dict) or key not in node:
        return False
    node[key] = to_node(d, value)
    return True


def get_in(d, node, path):
    cur = node
    for k in path:
        cur = val(d, cur[k])
    return cur


def set_block_text(d, block, text):
    """portable text block -> 只留 1 个 span，文本换成 text"""
    if not isinstance(block, dict) or "children" not in block:
        return
    arr = val(d, block["children"])
    if not isinstance(arr, list) or not arr:
        return
    span = val(d, arr[0])
    if isinstance(span, dict) and "text" in span:
        span["text"] = to_node(d, text)
        span["marks"] = to_node(d, [])
    del arr[1:]
    if "markDefs" in block:
        block["markDefs"] = to_node(d, [])


def apply_image(d, img, nid, w, h, alt, img_map):
    """改图片的 ref / alt / lqip。dimensions 保持原值——
    本页所有图片都有组件写死的 mockup 宽高，aspect-ratio 由 mockup 决定，
    改 dimensions 反而可能和 JS 的字符串化结果不一致。"""
    old = val(d, img.get("url")) if "url" in img else ""
    m = re.search(r"image-([a-f0-9]{20,})-(\d+)x(\d+)-(\w+)", old or "")
    if m:
        img_map[m.group(1)] = (nid, w, h)
    if "url" in img:
        set_leaf(d, img, "url", f"image-{nid}-{w}x{h}-webp")
    if "alt" in img:
        set_leaf(d, img, "alt", alt)
    if "lqip" in img:
        lq = make_lqip(nid, w, h)
        if lq:
            set_leaf(d, img, "lqip", lq)


# ============================================================ payload
def build_payload():
    p = load_payload(os.path.join(SRC_PAGE, "_payload.json"))
    d = p.d
    made = unshare(d)
    note(f"解绑共享字符串节点 {made} 个")
    img_map = {}
    orig = {}

    page = p.node([PAGE_KEY])[1]

    # ---- hero
    hero = val(d, page["hero"])
    orig["h1"] = get_in(d, hero, ["h1"])
    orig["title"] = [val(d, x) for x in val(d, hero["title"])]
    orig["big"] = get_in(d, hero, ["big"])
    orig["banner"] = [val(d, x) for x in val(d, hero["banner"])]
    set_leaf(d, hero, "h1", HERO_H1)
    tarr = val(d, hero["title"])
    for i, t in enumerate(HERO_TITLE):
        if i < len(tarr):
            tarr[i] = to_node(d, t)
    del tarr[len(HERO_TITLE):]
    set_leaf(d, hero, "big", HERO_BIG)
    barr = val(d, hero["banner"])
    for i, t in enumerate(HERO_BANNER):
        if i < len(barr):
            barr[i] = to_node(d, t)
    del barr[len(HERO_BANNER):]
    # hero.text：收敛成 1 个 block / 1 个 span，去掉内链
    tblocks = val(d, hero["text"])
    if isinstance(tblocks, list) and tblocks:
        set_block_text(d, val(d, tblocks[0]), HERO_TEXT)
        del tblocks[1:]
    # hero.images
    himgs = val(d, hero["images"])
    for i, (nid, w, h, alt) in enumerate(HERO_IMAGES):
        if i < len(himgs):
            node = val(d, himgs[i])
            img = val(d, node.get("image")) if isinstance(node, dict) else None
            if isinstance(img, dict):
                apply_image(d, img, nid, w, h, alt, img_map)
    note(f"hero 已改（h1 / title {len(HERO_TITLE)} / banner {len(HERO_BANNER)} / 图 {len(HERO_IMAGES)}）")

    # ---- years
    years = val(d, page["years"])
    orig["surtitles"] = [val(d, x) for x in val(d, years["surtitles"])]
    orig["years_text"] = get_in(d, years, ["text"])
    orig["years_list"] = []
    sarr = val(d, years["surtitles"])
    for i, t in enumerate(YEARS_SURTITLES):
        if i < len(sarr):
            sarr[i] = to_node(d, t)
    del sarr[len(YEARS_SURTITLES):]
    set_leaf(d, years, "text", YEARS_TEXT)
    larr = val(d, years["list"])
    for i, t in enumerate(YEARS_LIST):
        if i >= len(larr):
            break
        node = val(d, larr[i])
        blocks = val(d, node.get("content")) if isinstance(node, dict) else None
        if isinstance(blocks, list) and blocks:
            b0 = val(d, blocks[0])
            ch = val(d, b0.get("children")) if isinstance(b0, dict) else None
            if isinstance(ch, list) and ch:
                sp = val(d, ch[0])
                if isinstance(sp, dict) and "text" in sp:
                    orig["years_list"].append(val(d, sp["text"]))
            set_block_text(d, b0, t)
            del blocks[1:]
    yimgs = val(d, years["images"])
    for i, (nid, w, h, alt) in enumerate(YEARS_IMAGES):
        if i < len(yimgs):
            node = val(d, yimgs[i])
            img = val(d, node.get("image")) if isinstance(node, dict) else None
            if isinstance(img, dict):
                apply_image(d, img, nid, w, h, alt, img_map)
    note(f"years 已改（surtitles {len(YEARS_SURTITLES)} / list {len(YEARS_LIST)} / 图 {len(YEARS_IMAGES)}）")

    # ---- imageFull
    imf = val(d, page["imageFull"])
    if isinstance(imf, dict) and "image" in imf:
        img = val(d, imf["image"])
        if isinstance(img, dict):
            apply_image(d, img, IMAGE_FULL[0], IMAGE_FULL[1], IMAGE_FULL[2], IMAGE_FULL[3], img_map)
    note("imageFull 已改")

    # ---- about.title（组件没渲染，但含法语残留）
    ab = val(d, page["about"])
    if isinstance(ab, dict) and "title" in ab:
        arr = val(d, ab["title"])
        if isinstance(arr, list):
            for i, t in enumerate(ABOUT_TITLE):
                if i < len(arr):
                    arr[i] = to_node(d, t)
            del arr[len(ABOUT_TITLE):]
    note("about.title 已改")

    # ---- seo（页面级）
    seo = val(d, page["seo"])
    if isinstance(seo, dict):
        set_leaf(d, seo, "title", SEO_TITLE)
        set_leaf(d, seo, "description", SEO_DESC)
        img = val(d, seo.get("image")) if "image" in seo else None
        if isinstance(img, dict) and "url" in img:
            set_leaf(d, img, "url", OUR_OG)
    note("页面 seo 已改")

    # ---- 删掉别人的团队 / 奖项 / 客户（组件是 v-if，置 null 即可）
    for key in ("team", "awards", "clients"):
        if key in page:
            page[key] = to_node(d, None)
    note("team / awards / clients 置空")

    # ---- site-config
    _build_config(d, p)

    # ---- 清理未被引用的原站品牌字符串
    cleaned = 0
    for i, x in enumerate(d):
        if not isinstance(x, str) or not x:
            continue
        low = x.lower()
        if x.startswith("GTM-"):
            d[i] = ""
        elif "@" in x and "akaru" in low:
            d[i] = ""
        elif re.match(r"^0\d[\d\s]{6,}$", x):
            d[i] = ""
        elif "google.com/maps" in low:
            d[i] = GITHUB
        elif x.startswith(("http", "/cdn", "image-")):
            if re.search(r"akaru|agence|lyon", low):
                d[i] = GITHUB
            else:
                continue
        elif re.search(r"akaru|agence|lyon", low):
            d[i] = BRAND
        else:
            continue
        cleaned += 1
    note(f"payload 品牌字符串清理 {cleaned} 处")
    note(f"payload 孤立字符串清空 {blank_orphans(d)} 个（被删区块的原站数据）")

    p.dump(os.path.join(DST, "about", "_payload.json"))
    return img_map, orig


def _build_config(d, p):
    base = ["sanity-8xXmCaiUy-Kv4OSHw1_UdFV4XSzFLmn-7BIYHlTKtz4", "data"]

    links = p.items(base + ["header", "links"])
    for i, ref in enumerate(links):
        node = val(d, ref)
        if i < len(NAV):
            set_leaf(d, node, "title", NAV[i]["title"])
            if NAV[i].get("external"):
                node["external"] = to_node(d, True)
                node["target"] = to_node(d, "_blank")
                set_leaf(d, node, "to", NAV[i]["to"])
                node.pop("parentDocument", None)
            else:
                node.pop("external", None)
                node.pop("target", None)
                set_leaf(d, node, "to", nav_to(NAV[i]))
    p.truncate(base + ["header", "links"], len(NAV))
    note(f"导航 {len(links)} -> {len(NAV)}")

    slinks = p.items(base + ["socials", "links"])
    for i, ref in enumerate(slinks):
        node = val(d, ref)
        if i < len(SOCIALS):
            set_leaf(d, node, "title", SOCIALS[i]["title"])
            set_leaf(d, node, "to", SOCIALS[i]["to"])
            node["external"] = to_node(d, True)
            node["target"] = to_node(d, "_blank")
    p.truncate(base + ["socials", "links"], len(SOCIALS))
    note(f"社交 {len(slinks)} -> {len(SOCIALS)}")

    addr = p.items(base + ["contact", "address"])
    for i, ref in enumerate(addr):
        blk = val(d, ref)
        if i < len(ADDRESS):
            set_block_text(d, blk, ADDRESS[i])
    p.truncate(base + ["contact", "address"], len(ADDRESS))
    p.truncate(base + ["contact", "mails"], 0)
    p.truncate(base + ["contact", "phoneNumbers"], 0)
    note("联系信息：地址改写，邮箱/电话清空")

    foot = p.node(base + ["footer"])[1]
    set_leaf(d, foot, "copyright", COPYRIGHT)
    p.truncate(base + ["footer", "links"], 0)
    note("页脚已改")

    try:
        for key in ("projects", "experises", "pages"):
            p.truncate(base + ["slugs", key], 0)
        note("slugs 清空")
    except Exception as e:
        note(f"slugs 跳过: {e}")

    loc = p.node(base + ["locales"])[1]
    n_loc = 0
    for k, v in LOCALES.items():
        if isinstance(loc, dict) and k in loc:
            set_leaf(d, loc, k, v)
            n_loc += 1
    note(f"locales 界面文案中文化 {n_loc} 项")

    try:
        p.set(base + ["seo", "title"], SEO_TITLE)
        p.set(base + ["seo", "description"], SEO_DESC)
        p.set(base + ["seo", "image", "url"], OUR_OG)
    except Exception as e:
        note(f"site-config seo 跳过: {e}")

    try:
        p.set(base + ["gtm_id"], "")
    except Exception:
        pass
    try:
        p.set(base + ["header", "video"], NAV_VIDEO)
        note("导航视频：换成自有封面，不请求外网")
    except Exception as e:
        note(f"导航视频跳过: {e}")


# ============================================================ HTML
def build_html(img_map, orig):
    h = open(os.path.join(SRC_PAGE, "index.html"), encoding="utf-8").read()

    # ---- 先把内联 __NUXT_DATA__ 挖出来：后面的全局文本替换会误伤它
    m = re.search(r'(<script[^>]*id="__NUXT_DATA__"[^>]*>)(.*?)(</script>)', h, re.S)
    nuxt_open, nuxt_raw, nuxt_close = m.group(1), m.group(2), m.group(3)
    nuxt_open = nuxt_open.replace("/agence-web-lyon/_payload.json", "/about/_payload.json")
    NUXT_HOLE = "\x00NUXT_DATA_HOLE\x00"
    h = h[:m.start()] + NUXT_HOLE + h[m.end():]

    # ---- head
    h = re.sub(r'<html\s+lang="[^"]*"', '<html lang="zh-CN"', h, count=1)
    h, n1 = re.subn(r'<link[^>]*href="/__blocked__/gtm\.js[^>]*>', "", h)
    h, n2 = re.subn(r'<link[^>]*rel="alternate"[^>]*>', "", h)
    h, n3 = re.subn(r'<link[^>]*id="i18n-[^"]*"[^>]*>', "", h)
    h, n4 = re.subn(r'<link[^>]*rel="canonical"[^>]*>', "", h)
    h = re.sub(r"<title>.*?</title>", f"<title>{SEO_TITLE}</title>", h, count=1)
    for attr, v in (('name="description"', SEO_DESC),
                    ('property="og:description"', SEO_DESC),
                    ('name="twitter:description"', SEO_DESC),
                    ('property="og:title"', SEO_TITLE),
                    ('name="twitter:title"', SEO_TITLE),
                    ('property="og:site_name"', SEO_TITLE),
                    ('name="apple-mobile-web-app-title"', BRAND),
                    ('property="og:url"', "/about/")):
        h = re.sub(r'(<meta ' + re.escape(attr) + r' content=")[^"]*(")',
                   lambda mm, vv=v: mm.group(1) + vv + mm.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:image" content=")[^"]*(")',
               lambda mm: mm.group(1) + OUR_OG + mm.group(2), h)
    h = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")',
               lambda mm: mm.group(1) + OUR_OG + mm.group(2), h)
    # 奖项区块已删：去掉奖杯 GLB 预取与 AwardList 样式
    h, n_glb = re.subn(r'<link rel="prefetch" href="/_nuxt/[^"]*\.glb">', "", h)
    h, n_aw = re.subn(r'<link[^>]*href="/_nuxt/AwardList[^"]*"[^>]*>', "", h)
    note(f"去掉 GLB 预取 {n_glb} 处、AwardList 样式 {n_aw} 处")
    # JSON-LD 面包屑（法语）直接删
    h, n5 = re.subn(r'<script[^>]*type="application/ld\+json"[^>]*>.*?</script>', "", h, flags=re.S)
    # payload 预取地址
    h = h.replace("/agence-web-lyon/_payload.json", "/about/_payload.json")
    note(f"head: lang/标题/描述/og 已改，删 GTM({n1}) alternate({n2}) i18n({n3}) "
         f"canonical({n4}) ld+json({n5})")

    # ---- 导航 4 项
    pat = re.compile(r'<(?:li|a) class="[^"]*TheNavigation-item[^"]*"')
    for i, spec in enumerate(NAV):
        starts = [mm.start() for mm in pat.finditer(h)]
        if i >= len(starts):
            break
        s = starts[i]
        e = h.find("</li>", s)
        if e < 0:
            e = h.find("</a>", s)
        span = (s, e)
        old_titles = ["Projets", "Expertises", "Agence", "Contact"]
        old_hrefs = ["/projets/", "/expertises/", "/agence-web-lyon/", "/contact/"]
        if i < len(old_titles):
            h, _ = sub_in(h, span, f'title="{old_titles[i]}"', f'title="{spec["title"]}"', count=-1)
            h, _ = sub_node(h, old_titles[i], spec["title"], span)
            href = spec["to"] if spec.get("external") else (
                f"/apps/{spec['to']['params']['uid']}/" if spec["to"].get("name") == "works-uid___fr"
                else "/about/")
            h, _ = sub_in(h, span, f'href="{old_hrefs[i]}"', f'href="{href}"', count=-1)
    note("导航 4 项已改")

    # ---- hero
    h, c = sub_text_full(h, orig["h1"], HERO_H1)
    note(f"hero h1 替换 {c} 处")
    # title 三个 <p>
    for i, t in enumerate(orig["title"]):
        if i >= len(HERO_TITLE):
            break
        h, c = sub_node_global(h, t, HERO_TITLE[i])
        note(f"hero title[{i}] 替换 {c} 处")
    h, c = sub_node_global(h, orig["big"], HERO_BIG)
    note(f"hero big 替换 {c} 处")
    # title[1] 后面紧跟 <small>，文本节点是「au 」（带尾空格），>au< 匹配不到
    h, c = re.subn(r">" + re.escape(orig["title"][1]) + r" (<small)",
                   lambda mm: ">" + HERO_TITLE[1] + " " + mm.group(1), h)
    note(f"hero title[1]（带尾空格）替换 {c} 处")
    # hero.text：整块 <p> 内部重写（去掉内链）
    m = re.search(r'(<div class="AgencyHero-text[^"]*"[^>]*>)(.*?)(</div>)', h, re.S)
    if m:
        h = (h[:m.start(2)] + f"<!--[--><p><!--[-->{HERO_TEXT}<!--]--></p><!--]-->"
             + h[m.end(2):])
        note("hero text 已重写")
    # banner 9 项
    nb = 0
    for i, old in enumerate(orig["banner"]):
        if i >= len(HERO_BANNER):
            break
        h, c = sub_node_global(h, old, HERO_BANNER[i])
        nb += c
    note(f"hero banner 替换 {nb} 处")

    # ---- years
    ns = 0
    for i, old in enumerate(orig["surtitles"]):
        if i >= len(YEARS_SURTITLES):
            break
        h, c = sub_node_global(h, old, YEARS_SURTITLES[i])
        ns += c
    note(f"years surtitles 替换 {ns} 处")
    # years.text：模板原文用的是 U+2011 连字符，和 payload 里的普通连字符不一样，
    # 按字符串匹配会落空，这里按结构整段替换
    h, c = re.subn(
        r'(<p class="SplitText AnimatedSplitText --anim-text AgencyYears-innerText"[^>]*>'
        r"<span[^>]*><span class='indent'></span>)(.*?)(</span></p>)",
        lambda mm: mm.group(1) + YEARS_TEXT + mm.group(3), h, flags=re.S)
    note(f"years text 替换 {c} 处")
    # years.list：按 item 顺序重写 <p>（倒序，避免偏移失效）
    nl = 0
    for i, mm in reversed(list(enumerate(
            re.finditer(r'(<div class="AgencyYears-itemText (?:[^"]*)"[^>]*>)(.*?)(</div>)', h, re.S)))):
        if i >= len(YEARS_LIST):
            continue
        new_inner = f"<!--[--><p><!--[-->{YEARS_LIST[i]}<!--]--></p><!--]-->"
        h = h[:mm.start(2)] + new_inner + h[mm.end(2):]
        nl += 1
    note(f"years list 重写 {nl} 处")

    # ---- 删掉别人的团队 / 奖项 / 客户：整块换成 v-if 的注释节点
    for marker in ("AgencyTeam", "AgencyAwards", "AgencyClients"):
        i = h.find(f'class="{marker}')
        if i < 0:
            note(f"删除 {marker}: 未找到")
            continue
        s = h.rfind("<div", 0, i)
        e = block_end(h, s)
        if e < 0:
            note(f"删除 {marker}: 块边界失败")
            continue
        h = h[:s] + "<!---->" + h[e:]
        note(f"删除 {marker}: 已换成 <!---->")

    # ---- 联系地址块（含 Google Maps 链接）换成 2 行
    def _addr(mm):
        head = re.sub(r'href="[^"]*"', f'href="{GITHUB}"', mm.group(1))
        body = ('<!--[--><!--[--><p><!--[-->%s<!--]--></p>'
                '<p><!--[-->%s<!--]--></p><!--]--><!--]-->' % (ADDRESS[0], ADDRESS[1]))
        return head + body + mm.group(3)
    h, na = re.subn(r'(<a\b[^>]*href="https://www\.google\.com/maps[^"]*"[^>]*>)(.*?)(</a>)',
                    _addr, h, flags=re.S)
    note(f"联系地址块替换 {na} 处")

    # ---- 社交链接统一换成 GitHub（首页同款），再减到 1 个
    h, n_sd = fix_socials_dom(h)
    note(f"社交链接统一为 GitHub {n_sd} 组")

    # ---- 邮箱 / 电话 / 社交 / 法律页
    h, n_ml = re.subn(r'<a class="AppLink InfosContact-phone[^"]*" href="mailto:[^"]*"[^>]*>.*?</a>',
                      '', h, flags=re.S)
    h, n_ph = re.subn(r'<a class="AppLink InfosContact-phone[^"]*" href="tel:[^"]*"[^>]*>.*?</a>',
                      '', h, flags=re.S)
    n_so = 0
    for mm in list(re.finditer(r'<div class="InfosContact-col --socials[^"]*"[^>]*>', h))[::-1]:
        s = mm.end()
        e = h.find("</div>", s)
        blk = h[s:e]
        st = [x.start() for x in re.finditer(r'<a class="AppLink InfosContact-social', blk)]
        for x in reversed(st[1:]):
            ee = blk.find("</a>", x)
            blk = blk[:x] + blk[ee + 4:]
            n_so += 1
        h = h[:s] + blk + h[e:]
    h, n_lg = re.subn(r'<!--\[--><a href="/mentions-legales/"[^>]*>.*?</a><!--\]-->',
                      '<!--[--><!--]-->', h, flags=re.S)
    note(f"联系区：邮箱 {n_ml}，电话 {n_ph}，社交删 {n_so}，法律链接 {n_lg}")

    # ---- 版权（chunk 已 patch 成 " 王祎© "+年份，SSR 文本要带前导空格）
    h, c = sub_text(h, " Akaru© 2026", " " + COPYRIGHT)
    note(f"版权替换 {c} 处")

    # ---- chunk 里硬编码的界面文案
    h, n_ui = re.subn(r">Menu<", ">菜单<", h)
    h, n_ui2 = re.subn(r">soon<", ">查看<", h)
    note(f"界面文案（Menu/soon）替换 {n_ui + n_ui2} 处")

    # ---- 导航悬停视频封面
    h, nvp = re.subn(r'(<figure class="VideoLoop TheNavigation-video"[^>]*>.*?<img src=")[^"]*(")',
                     lambda mm: mm.group(1) + NAV_POSTER + mm.group(2), h, flags=re.S)
    note(f"导航视频封面替换 {nvp} 处")

    # ---- 图片映射到自有 WebP
    h = map_images(h, img_map, {})
    note("图片引用已映射到自有 WebP")

    # ---- 残留法语 alt
    h, nalt = re.subn(r'alt="[^"]*(?:agence|Akaru|akaru|site vitrine|projet|lyon)[^"]*"',
                      'alt=""', h, flags=re.I)
    note(f"清理法语 alt {nalt} 处")

    # ---- 回填内联 __NUXT_DATA__
    new_raw, nd = fix_nuxt_data_raw(nuxt_raw, img_map, path="/about/")
    try:
        ndata = json.loads(new_raw)
        no = blank_orphans(ndata)
        new_raw = json.dumps(ndata, ensure_ascii=False, separators=(",", ":"))
        note(f"__NUXT_DATA__ 孤立节点清空 {no} 个")
    except Exception as e:
        note(f"__NUXT_DATA__ 孤立清理跳过: {e}")
    h = h.replace(NUXT_HOLE, nuxt_open + new_raw + nuxt_close)
    note(f"__NUXT_DATA__ 同步改写 {nd} 处")

    open(os.path.join(DST, "about", "index.html"), "w", encoding="utf-8").write(h)


if __name__ == "__main__":
    print("== payload ==")
    img_map, orig = build_payload()
    print(f"  图片映射 {len(img_map)} 条")
    print("== HTML ==")
    build_html(img_map, orig)
    print("== 完成 ==")
