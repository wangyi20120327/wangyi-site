# -*- coding: utf-8 -*-
"""App 介绍页构建（Narvyn / 拾册）：把镜像的项目详情页改造成 App 介绍页。

两个页面共用一套流程，配置在 PAGES 里。
关键点（都是实测踩出来的）：
  1. payload 的页面数据键必须改名：客户端用 `get-page-${uid}-${locale}` 取数，
     uid 来自路由参数（/apps/:uid()/）。不改名 → useAsyncData 缓存 miss →
     重新向 Sanity 发请求（外网请求）+ 404。
  2. app state 的 `path` 字段必须最后写（否则会被品牌清扫改成「王祎」）。
  3. slices 的 componentName 顺序不能动（_nuxt/C0wiM8IF.js 会动态算
     --is-first-slice / --is-after-X / --is-before-X / --is-last-slice）。
  4. 图片 alt 必须非空（AppImage 兜底是硬编码法语 alt）。
  5. hero 按钮的可见文案取自 link.title（需配合 patch_chunks 的按钮文案补丁）。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

from buildlib import (SRC, DST, load_payload, unshare, to_node, map_images,
                      make_lqip, block_end, esc, blank_orphans)
from build_home import (BRAND, GITHUB, NAV, SOCIALS, ADDRESS, COPYRIGHT, LOCALES,
                        NAV_VIDEO, NAV_POSTER, OUR_OG, sub_text, sub_in,
                        sub_text_all, sub_node, sub_any, sub_re_in,
                        fix_nuxt_data_raw, nav_to, fix_socials_dom)
from build_about import _build_config, sub_node_global

SPECIAL = {"Reactive", "ShallowReactive", "Ref", "ShallowRef", "EmptyRef",
           "EmptyShallowRef", "NuxtError", "Empty"}

log = []


def note(msg):
    log.append(msg)
    print("  " + msg)


# ============================================================ 页面配置
PAGES = {
    "shice": dict(
        src="archidomo",
        out=os.path.join("apps", "shice"),
        path="/apps/shice/",
        old_key="get-page--archidomo-fr",
        new_key="get-page--shice-fr",
        seo_title="拾册 · 王祎",
        seo_desc=("拾册：教材库浏览 + 教材 PDF 下载器（安卓）。"
                  "五维组合筛选、详情页实时预览、自动合并 PDF。"),
        hero=dict(
            title="拾册",
            baseline="把整本教材，装进口袋。",
            date="v3.5",
            categories=["Android"],
            skills=["教材库浏览", "五维组合筛选", "详情页实时预览",
                    "自动合并 PDF", "断点续传", "离线可用"],
            text=("教材库浏览 + 教材 PDF 下载器。学段、年级、学科、出版社四维联动筛选，"
                  "下之前先看清每一页；下完自动合并成一本，直接存进系统下载目录。"),
            image=("shice-cover", 1920, 1080, "拾册 应用界面"),
            link=dict(title="下载 v3.5", to="/downloads/shice-v3.5.apk", external=True),
        ),
        slices=[
            dict(image=("shice-cover", 1920, 1080, "拾册 应用界面")),
            dict(image=("shice-shot-1-filter", 1080, 2208, "拾册 五维筛选")),
            dict(title="三个核心功能",
                 text=("五维组合筛选、详情页实时预览、自动合并 PDF —— "
                       "从找到教材到存进手机，全程不用离开这个 App。"),
                 images=[("shice-shot-2-detail", 1080, 2208, "拾册 详情页"),
                         ("shice-shot-3-shelf", 1080, 2208, "拾册 书架"),
                         ("shice-shot-4-download", 1080, 2208, "拾册 下载")]),
            dict(title="下之前先看清每一页",
                 text=("详情页直接预览教材内页，页数、清晰度、是否完整一目了然，"
                       "不用下完才发现不对。"),
                 images=[("shice-shot-5-local", 1080, 2208, "拾册 本地教材"),
                         ("shice-shot-6-preview", 1080, 2208, "拾册 预览")]),
            dict(title="为手机而做",
                 text=("深色墨玻璃界面，单手可操作；下载在后台跑，"
                       "断网了也能接着下。"),
                 images=[("shice-shot-7-settings", 1080, 2208, "拾册 设置"),
                         ("shicefeat1", 1200, 573, "拾册 筛选特性"),
                         ("shicefeat2", 1200, 573, "拾册 详情特性"),
                         ("shicefeat3", 1200, 573, "拾册 下载特性")]),
            dict(image=("shicefeat1", 1200, 573, "拾册 筛选特性")),
            dict(image=("shice-shot-3-shelf", 1080, 2208, "拾册 书架")),
            dict(title="下载 v3.5",
                 text=("限时版，2027-07-01 到期。装永久包可直接覆盖，数据保留。"),
                 images=[("shicefeat2", 1200, 573, "拾册 详情特性"),
                         ("shicefeat3", 1200, 573, "拾册 下载特性")]),
        ],
    ),
    "narvyn": dict(
        src="crosscall-stellar-x5",
        out=os.path.join("apps", "narvyn"),
        path="/apps/narvyn/",
        old_key="get-page--crosscall-stellar-x5-fr",
        new_key="get-page--narvyn-fr",
        seo_title="Narvyn · 王祎",
        seo_desc=("Narvyn：内容聚合客户端（安卓）。瀑布流浏览、分段多连接下载、"
                  "内置 Windows 模拟器 —— 看到就下，下完就玩。"),
        hero=dict(
            title="Narvyn",
            baseline="看到就下，下完就玩",
            date="v1.6.1",
            categories=["Android"],
            skills=["瀑布流浏览", "分段多连接下载", "断点续传",
                    "内置 Windows 模拟器", "解压即用", "离线缓存"],
            text=("内容聚合客户端：浏览 → 下载 → 解压 → 内置 Windows 模拟器。"
                  "手机上直接跑 PC 程序，看到就能下，下完就能玩。"),
            image=("narvyn-cover", 1920, 1080, "Narvyn 应用界面"),
            # 用户明确要求两个软件都要有下载入口（两个官网要合并到这一个站）
            # APK = Narvyn/narvyn/build/app/outputs/apk/release/app-release.apk
            #       （双架构 arm64-v8a + x86_64，31,034,213 B，sha1 2DB3C81D… 与 narvyn/update.json 一致）
            link=dict(title="下载 v1.6.1", to="/downloads/narvyn-v1.6.1.apk", external=True),
        ),
        slices=[
            dict(image=("narvyn-cover", 1920, 1080, "Narvyn 应用界面")),
            dict(title="刷到就能下",
                 text=("首页瀑布流，资源一眼看完；点开就是详情，"
                       "不用跳转、不用注册。"),
                 images=[("narvyn-shot-home", 720, 1280, "Narvyn 首页"),
                         ("narvyn-shot-detail", 720, 1280, "Narvyn 详情")]),
            dict(title="下载不等人",
                 text=("分段多连接下载，断点续传；失败了自己重试，"
                       "下完自动解压。"),
                 images=[("narvyn-shot-downloads", 720, 1280, "Narvyn 下载中心"),
                         ("narvyn-shot-resource", 720, 1280, "Narvyn 资源页"),
                         ("narvyn-shot-settings", 720, 1280, "Narvyn 设置")]),
            dict(title="手机上跑 PC 程序",
                 text=("内置 Windows 模拟器，下载的资源直接在里面打开运行，"
                       "不用再找别的工具。"),
                 images=[("narvyn-shot-emulator", 720, 1280, "Narvyn 模拟器"),
                         ("narvynfeat3", 1200, 573, "Narvyn 模拟器特性")]),
            dict(image=("narvynfeat1", 1200, 573, "Narvyn 首页特性")),
            dict(image=("narvyn-shot-home", 720, 1280, "Narvyn 首页")),
            dict(title="下载 v1.6.1",
                 text=("v1.6.1，31.0 MB。装完直接打开就能用。"),
                 images=[("narvynfeat1", 1200, 573, "Narvyn 首页特性"),
                         ("narvynfeat2", 1200, 573, "Narvyn 下载特性"),
                         ("narvynfeat3", 1200, 573, "Narvyn 模拟器特性"),
                         ("narvyn-shot-detail", 720, 1280, "Narvyn 详情")]),
        ],
    ),
}


# ============================================================ devalue 辅助
def val(d, ref):
    if isinstance(ref, int):
        v = d[ref]
        if isinstance(v, list) and v and isinstance(v[0], str) and v[0] in SPECIAL:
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


def apply_image(d, img, spec, img_map, alt_map=None):
    nid, w, h, alt = spec
    old = val(d, img.get("url")) if "url" in img else ""
    m = re.search(r"image-([a-f0-9]{20,})-(\d+)x(\d+)-(\w+)", old or "")
    if m:
        img_map[m.group(1)] = (nid, w, h)
    if alt_map is not None and "alt" in img:
        old_alt = val(d, img["alt"])
        if isinstance(old_alt, str) and old_alt:
            alt_map[old_alt] = alt
    if "url" in img:
        set_leaf(d, img, "url", f"image-{nid}-{w}x{h}-webp")
    if "alt" in img:
        set_leaf(d, img, "alt", alt)
    if "lqip" in img:
        lq = make_lqip(nid, w, h)
        if lq:
            set_leaf(d, img, "lqip", lq)


# ============================================================ payload
def build_payload(cfg):
    src_dir = os.path.join(SRC, "projets", cfg["src"])
    p = load_payload(os.path.join(src_dir, "_payload.json"))
    d = p.d
    made = unshare(d)
    note(f"解绑共享字符串节点 {made} 个")
    img_map = {}
    alt_map = {}
    orig = {"hero": {}, "slices": []}

    root = p.node([])[1] if False else val(d, d[0]["data"])
    page = val(d, root[cfg["old_key"]])

    # ---- hero
    hero = val(d, page["hero"])
    hc = cfg["hero"]
    orig["hero"]["title"] = get_in(d, hero, ["title"])
    orig["hero"]["baseline"] = get_in(d, hero, ["baseline"])
    orig["hero"]["date"] = get_in(d, hero, ["date"])
    orig["hero"]["categories"] = []
    carr_raw = val(d, hero.get("categories", []))
    for cref in carr_raw:
        cnode = val(d, cref)
        if isinstance(cnode, dict) and "title" in cnode:
            orig["hero"]["categories"].append(val(d, cnode["title"]))
    orig["hero"]["skills"] = [val(d, x) for x in val(d, hero.get("skills", []))]
    orig["hero"]["text"] = []
    tblocks = val(d, hero.get("text", []))
    for b in tblocks:
        bb = val(d, b)
        ch = val(d, bb.get("children")) if isinstance(bb, dict) else None
        if isinstance(ch, list):
            orig["hero"]["text"].append("".join(
                str(val(d, val(d, c).get("text", ""))) for c in ch))
    set_leaf(d, hero, "title", hc["title"])
    set_leaf(d, hero, "baseline", hc["baseline"])
    set_leaf(d, hero, "date", hc["date"])
    for i, cref in enumerate(carr_raw):
        cnode = val(d, cref)
        if isinstance(cnode, dict) and "title" in cnode and i < len(hc["categories"]):
            set_leaf(d, cnode, "title", hc["categories"][i])
    del carr_raw[len(hc["categories"]):]
    sarr = val(d, hero.get("skills", []))
    for i, t in enumerate(hc["skills"]):
        if i < len(sarr):
            sarr[i] = to_node(d, t)
    del sarr[len(hc["skills"]):]
    if isinstance(tblocks, list) and tblocks:
        set_block_text(d, val(d, tblocks[0]), hc["text"])
        del tblocks[1:]
    himg = val(d, hero.get("image"))
    if isinstance(himg, dict):
        apply_image(d, himg, hc["image"], img_map, alt_map)
    link = val(d, hero.get("link"))
    if isinstance(link, dict):
        orig["hero"]["link_to"] = val(d, link.get("to"))
        orig["hero"]["link_title"] = val(d, link.get("title"))
        set_leaf(d, link, "title", hc["link"]["title"])
        set_leaf(d, link, "to", hc["link"]["to"])
        if hc["link"].get("external"):
            link["external"] = to_node(d, True)
            link["target"] = to_node(d, "_blank")
        # trailingSlash 置 false：AppLink 默认会给字符串 to 补尾斜杠，
        # /downloads/shice-v3.5.apk 会被变成 .../apk/ → 404
        link["trailingSlash"] = to_node(d, False)
    note(f"hero 已改（title/baseline/date/categories{len(hc['categories'])}/"
         f"skills{len(hc['skills'])}/text/图/link）")

    # ---- slices（componentName 顺序不动）
    slices = val(d, page.get("slices", []))
    for i, sref in enumerate(slices):
        s = val(d, sref)
        if not isinstance(s, dict) or i >= len(cfg["slices"]):
            continue
        sc = cfg["slices"][i]
        rec = {"componentName": val(d, s.get("componentName")),
               "title": val(d, s.get("title")) if "title" in s else None,
               "text": None}
        if "image" in s:
            img = val(d, s["image"])
            if isinstance(img, dict) and "image" in sc:
                apply_image(d, img, sc["image"], img_map, alt_map)
        if "images" in s:
            arr = val(d, s["images"])
            if isinstance(arr, list):
                for j, iref in enumerate(arr):
                    img = val(d, iref)
                    if isinstance(img, dict) and "images" in sc and j < len(sc["images"]):
                        apply_image(d, img, sc["images"][j], img_map, alt_map)
        if "title" in s and "title" in sc:
            set_leaf(d, s, "title", sc["title"])
        if "text" in s and "text" in sc:
            blocks = val(d, s["text"])
            if isinstance(blocks, list) and blocks:
                b0 = val(d, blocks[0])
                ch = val(d, b0.get("children")) if isinstance(b0, dict) else None
                if isinstance(ch, list):
                    rec["text"] = "".join(
                        str(val(d, val(d, c).get("text", ""))) for c in ch)
                set_block_text(d, b0, sc["text"])
                del blocks[1:]
        orig["slices"].append(rec)
    note(f"slices 已改（{len(slices)} 个，componentName 顺序未动）")

    # ---- seo
    seo = val(d, page.get("seo"))
    if isinstance(seo, dict):
        set_leaf(d, seo, "title", cfg["seo_title"])
        set_leaf(d, seo, "description", cfg["seo_desc"])
        img = val(d, seo.get("image")) if "image" in seo else None
        if isinstance(img, dict) and "url" in img:
            set_leaf(d, img, "url", OUR_OG)
    note("页面 seo 已改")

    # ---- 页面数据键改名（客户端按 uid 取数）
    if cfg["old_key"] != cfg["new_key"]:
        root[cfg["new_key"]] = root.pop(cfg["old_key"])
        note(f"页面数据键改名 {cfg['old_key']} -> {cfg['new_key']}")

    # ---- site-config
    _build_config(d, p)

    # ---- 清理原站品牌字符串 + 孤立节点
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
        elif re.search(r"akaru|agence|lyon|archidomo|crosscall|stellar", low):
            d[i] = BRAND
        else:
            continue
        cleaned += 1
    note(f"payload 品牌字符串清理 {cleaned} 处")
    note(f"payload 孤立节点清空 {blank_orphans(d)} 个")

    out_dir = os.path.join(DST, cfg["out"])
    os.makedirs(out_dir, exist_ok=True)
    p.dump(os.path.join(out_dir, "_payload.json"))
    return img_map, orig, alt_map


# ============================================================ HTML
def build_html(cfg, img_map, orig, alt_map):
    src_dir = os.path.join(SRC, "projets", cfg["src"])
    h = open(os.path.join(src_dir, "index.html"), encoding="utf-8").read()
    hc = cfg["hero"]

    m = re.search(r'(<script[^>]*id="__NUXT_DATA__"[^>]*>)(.*?)(</script>)', h, re.S)
    nuxt_open, nuxt_raw, nuxt_close = m.group(1), m.group(2), m.group(3)
    nuxt_open = nuxt_open.replace(f"/projets/{cfg['src']}/_payload.json",
                                  f"{cfg['path']}_payload.json")
    NUXT_HOLE = "\x00NUXT_DATA_HOLE\x00"
    h = h[:m.start()] + NUXT_HOLE + h[m.end():]

    # ---- head
    h = re.sub(r'<html\s+lang="[^"]*"', '<html lang="zh-CN"', h, count=1)
    h, n1 = re.subn(r'<link[^>]*href="/__blocked__/gtm\.js[^>]*>', "", h)
    h, n2 = re.subn(r'<link[^>]*rel="alternate"[^>]*>', "", h)
    h, n3 = re.subn(r'<link[^>]*id="i18n-[^"]*"[^>]*>', "", h)
    h, n4 = re.subn(r'<link[^>]*rel="canonical"[^>]*>', "", h)
    h = re.sub(r"<title>.*?</title>", f"<title>{cfg['seo_title']}</title>", h, count=1)
    for attr, v in (('name="description"', cfg["seo_desc"]),
                    ('property="og:description"', cfg["seo_desc"]),
                    ('name="twitter:description"', cfg["seo_desc"]),
                    ('property="og:title"', cfg["seo_title"]),
                    ('name="twitter:title"', cfg["seo_title"]),
                    ('property="og:site_name"', cfg["seo_title"]),
                    ('name="apple-mobile-web-app-title"', BRAND),
                    ('property="og:url"', cfg["path"])):
        h = re.sub(r'(<meta ' + re.escape(attr) + r' content=")[^"]*(")',
                   lambda mm, vv=v: mm.group(1) + vv + mm.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:image" content=")[^"]*(")',
               lambda mm: mm.group(1) + OUR_OG + mm.group(2), h)
    h = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")',
               lambda mm: mm.group(1) + OUR_OG + mm.group(2), h)
    h, n5 = re.subn(r'<script[^>]*type="application/ld\+json"[^>]*>.*?</script>', "", h, flags=re.S)
    h = h.replace(f"/projets/{cfg['src']}/_payload.json", f"{cfg['path']}_payload.json")
    note(f"head: lang/标题/描述/og 已改，删 GTM({n1}) alternate({n2}) i18n({n3}) "
         f"canonical({n4}) ld+json({n5})")

    # ---- 导航 4 项
    pat = re.compile(r'<(?:li|a) class="[^"]*TheNavigation-item[^"]*"')
    old_titles = ["Projets", "Expertises", "Agence", "Contact"]
    old_hrefs = ["/projets/", "/expertises/", "/agence-web-lyon/", "/contact/"]
    for i, spec in enumerate(NAV):
        starts = [mm.start() for mm in pat.finditer(h)]
        if i >= len(starts):
            break
        s = starts[i]
        e = h.find("</li>", s) or h.find("</a>", s)
        span = (s, e)
        h, _ = sub_in(h, span, f'title="{old_titles[i]}"', f'title="{spec["title"]}"', count=-1)
        h, _ = sub_node(h, old_titles[i], spec["title"], span)
        href = spec["to"] if spec.get("external") else (
            f"/apps/{spec['to']['params']['uid']}/" if spec["to"].get("name") == "works-uid___fr"
            else "/about/")
        h, _ = sub_in(h, span, f'href="{old_hrefs[i]}"', f'href="{href}"', count=-1)
    note("导航 4 项已改")

    # ---- hero 文案
    ho = orig["hero"]
    # 模板标题里的连字符可能是 U+2011（不换行连字符），payload 里是普通连字符
    h, c = sub_node_global(h, ho["title"], hc["title"])
    if c == 0:
        h, c = sub_node_global(h, ho["title"].replace("-", "‑"), hc["title"])
    note(f"hero title 替换 {c} 处")
    # 标题变短后要摘掉 --longTitle（组件按 title.length>15 加的）
    if len(hc["title"]) <= 15:
        nlt = [0]

        def _strip(mm):
            cls = mm.group(1)
            if "--longTitle" not in cls.split():
                return mm.group(0)
            nlt[0] += 1
            return 'class="' + " ".join(c for c in cls.split() if c != "--longTitle") + '"'

        h = re.sub(r'class="([^"]*)"', _strip, h)
        note(f"摘掉 --longTitle {nlt[0]} 处")
    h, c = sub_node_global(h, ho["baseline"], hc["baseline"])
    note(f"hero baseline 替换 {c} 处")
    h, c = sub_text_full_local(h, ho["date"], hc["date"])
    note(f"hero date 替换 {c} 处")
    for i, old in enumerate(ho["categories"]):
        if i < len(hc["categories"]):
            h, c = sub_node_global(h, old, hc["categories"][i])
    # 分类只留 1 个：SSR 里多余的 <span class="WorkHero-category"> 也要删
    spans = list(re.finditer(r'<span class="WorkHero-category[^"]*"[^>]*>.*?</span>', h, re.S))
    for mm in reversed(spans[len(hc["categories"]):]):
        h = h[:mm.start()] + h[mm.end():]
    note(f"hero 分类 span：模板 {len(spans)} 个 -> 保留 {len(hc['categories'])} 个")
    for i, old in enumerate(ho["skills"]):
        if i < len(hc["skills"]):
            h, c = sub_node_global(h, old, hc["skills"][i])
    note(f"hero categories/skills 已改")
    # hero.description：整段重写（去掉内链 / strong）
    m2 = re.search(r'(<div class="WorkHero-description[^"]*"[^>]*>)(.*?)(</div>)', h, re.S)
    if m2:
        h = (h[:m2.start(2)] + f"<!--[--><p><!--[-->{hc['text']}<!--]--></p><!--]-->"
             + h[m2.end(2):])
        note("hero description 已重写")
    # hero 按钮文案（locales.seeProject -> link.title）
    # 按钮 href 换成新的 to（组件可能给原 URL 补过斜杠、& 也可能被转义，
    # 所以按标签定位，不做字符串匹配）
    h, nhref = re.subn(
        r'(<a class="AppLink AppButton --light WorkHero-button[^"]*" href=")[^"]*(")',
        lambda mm: mm.group(1) + hc["link"]["to"] + mm.group(2), h)
    note(f"hero 按钮 href 替换 {nhref} 处 -> {hc['link']['to']}")
    h, c = sub_text_full_local(h, "Voir le projet", hc["link"]["title"])
    old_lt = ho.get("link_title") or ho.get("title") or ""
    h, c2 = re.subn(r'title="' + re.escape(old_lt) + r'"',
                    f'title="{hc["link"]["title"]}"', h)
    note(f"hero 按钮文案替换 {c} 处，title 属性 {c2} 处")

    # ---- slices 文案
    ns = 0
    for i, rec in enumerate(orig["slices"]):
        if i >= len(cfg["slices"]):
            break
        sc = cfg["slices"][i]
        if rec.get("title") and "title" in sc:
            h, c = sub_node_global(h, rec["title"], sc["title"])
            ns += c
    note(f"slices 标题替换 {ns} 处")

    # slices 正文：按顺序重写每个 Slice*Text 容器
    ntext = 0
    for mm in reversed(list(re.finditer(
            r'(<div class="--(?:white|dark) Slice\w+ImagesText-text[^"]*"[^>]*>)(.*?)(</div>)',
            h, re.S))):
        # 找到这个容器属于第几个 slice（按出现顺序）
        ntext += 1
    # 逐个按顺序处理（正序，用 finditer 重新定位避免偏移问题）
    text_containers = [mm for mm in re.finditer(
        r'(<div class="--(?:white|dark) Slice\w+ImagesText-text[^"]*"[^>]*>)(.*?)(</div>)',
        h, re.S)]
    slice_text_idx = [i for i, sc in enumerate(cfg["slices"]) if "text" in sc]
    for k, mm in reversed(list(enumerate(text_containers))):
        if k >= len(slice_text_idx):
            continue
        sc = cfg["slices"][slice_text_idx[k]]
        new_inner = f"<!--[--><p><!--[-->{sc['text']}<!--]--></p><!--]-->"
        h = h[:mm.start(2)] + new_inner + h[mm.end(2):]
    note(f"slices 正文重写 {len(text_containers)} 个容器")

    # ---- WorkBackButton（客户端会解析成不存在的 /apps/）
    h, c = re.subn(r'(<a href="/projets/" class="AppLink WorkBackButton-button"[^>]*>)',
                   r'\1', h)
    h = h.replace('href="/projets/" class="AppLink WorkBackButton-button"',
                  'href="/about/" class="AppLink WorkBackButton-button"')
    note("WorkBackButton -> /about/")

    # ---- 联系地址块
    def _addr(mm):
        head = re.sub(r'href="[^"]*"', f'href="{GITHUB}"', mm.group(1))
        body = ('<!--[--><!--[--><p><!--[-->%s<!--]--></p>'
                '<p><!--[-->%s<!--]--></p><!--]--><!--]-->' % (ADDRESS[0], ADDRESS[1]))
        return head + body + mm.group(3)
    h, na = re.subn(r'(<a\b[^>]*href="https://www\.google\.com/maps[^"]*"[^>]*>)(.*?)(</a>)',
                    _addr, h, flags=re.S)
    note(f"联系地址块替换 {na} 处")

    # ---- 社交 / 邮箱 / 电话 / 法律页
    h, n_sd = fix_socials_dom(h)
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
    note(f"联系区：社交统一 {n_sd} 组，邮箱 {n_ml}，电话 {n_ph}，社交删 {n_so}，法律 {n_lg}")

    # ---- 版权 / 界面文案 / 视频封面
    h, c = sub_text(h, " Akaru© 2026", " " + COPYRIGHT)
    h, n_ui = re.subn(r">Menu<", ">菜单<", h)
    h, n_ui2 = re.subn(r">soon<", ">查看<", h)
    h, nvp = re.subn(r'(<figure class="VideoLoop TheNavigation-video"[^>]*>.*?<img src=")[^"]*(")',
                     lambda mm: mm.group(1) + NAV_POSTER + mm.group(2), h, flags=re.S)
    note(f"版权 {c}，界面文案 {n_ui + n_ui2}，视频封面 {nvp}")

    # ---- 图片映射 + alt 清理
    h = map_images(h, img_map, {})
    nalt = 0
    for old_alt, new_alt in alt_map.items():
        h, c = re.subn(r'alt="' + re.escape(old_alt) + r'"', f'alt="{new_alt}"', h)
        nalt += c
    h, nalt2 = re.subn(r'alt="[^"]*(?:agence|Akaru|akaru|archidomo|crosscall|stellar|site vitrine|projet|lyon)[^"]*"',
                       'alt=""', h, flags=re.I)
    note(f"图片映射完成，alt 替换 {nalt} 处，清理残留 alt {nalt2} 处")

    # ---- 回填内联 __NUXT_DATA__（path 必须传）
    new_raw, nd = fix_nuxt_data_raw(nuxt_raw, img_map, path=cfg["path"])
    try:
        ndata = json.loads(new_raw)
        def _unwrap(ref, dep=0):
            if isinstance(ref, int) and 0 <= ref < len(ndata) and dep < 6:
                v = ndata[ref]
                if isinstance(v, list) and v and isinstance(v[0], str) and v[0] in SPECIAL:
                    return _unwrap(v[1], dep + 1) if isinstance(v[1], int) else v[1]
                return v
            return ref
        if isinstance(ndata[0], dict) and " _errors".strip() in ndata[0]:
            errs = _unwrap(ndata[0]["_errors"])
            if isinstance(errs, dict) and cfg["old_key"] in errs:
                errs[cfg["new_key"]] = errs.pop(cfg["old_key"])
                note("app state _errors 页面键已改名")
        no = blank_orphans(ndata)
        new_raw = json.dumps(ndata, ensure_ascii=False, separators=(",", ":"))
        note(f"__NUXT_DATA__ 孤立节点清空 {no} 个")
    except Exception as e:
        note(f"__NUXT_DATA__ 孤立清理跳过: {e}")
    h = h.replace(NUXT_HOLE, nuxt_open + new_raw + nuxt_close)
    note(f"__NUXT_DATA__ 同步改写 {nd} 处")

    out_dir = os.path.join(DST, cfg["out"])
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(h)


def sub_text_full_local(html, old, new):
    """优先原样（含首尾空格）替换，匹配不到再退回 strip 版"""
    total = 0
    for o, v in ((old, new), (esc(old), esc(new))):
        c = html.count(o)
        if c:
            html = html.replace(o, v)
            total += c
    if total == 0 and old.strip() != old:
        for o, v in ((old.strip(), new), (esc(old.strip()), esc(new))):
            c = html.count(o)
            if c:
                html = html.replace(o, v)
                total += c
    return html, total


if __name__ == "__main__":
    which = sys.argv[1:] or list(PAGES)
    for name in which:
        if name not in PAGES:
            print(f"未知页面：{name}（可选 {list(PAGES)}）")
            continue
        cfg = PAGES[name]
        print(f"\n===== {name} =====")
        print("== payload ==")
        img_map, orig, alt_map = build_payload(cfg)
        print(f"  图片映射 {len(img_map)} 条")
        print("== HTML ==")
        build_html(cfg, img_map, orig, alt_map)
        print("== 完成 ==")
