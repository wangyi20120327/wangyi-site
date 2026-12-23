# -*- coding: utf-8 -*-
"""首页构建：把镜像首页改造成王祎软件聚合页。

保留全部区块骨架（HomeSticky 三个 step、动画钩子），只换内容与图片；
删除奖项区块（别人的奖项 + 商标 GLB）。
原文案一律从 payload 动态读取，不硬编码，避免与镜像版本漂移。
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

from buildlib import (SRC, DST, load_payload, unshare, to_node, map_images, fill_lqip,
                      remove_block, nth_item, sub_text, sub_in, block_end, esc,
                      REF_RE, make_lqip, blank_orphans)

# ============================================================ 内容定义
BRAND = "王祎"
GITHUB = "https://github.com/wangyi20120327"

SEO_TITLE = "王祎 · 软件作品集"
SEO_DESC = "王祎用 AI 做的两个安卓软件：Narvyn（内容聚合客户端）与拾册（教材 PDF 下载器）。"

HERO_TITLE = "王祎 · 独立开发者"
HERO_TEXT = "两个用 AI 做出来的安卓软件：Narvyn 和拾册。Vibe Coding，从想法到能用。"

FEATURED = [
    dict(title="Narvyn", baseline="看到就下，下完就玩", category="Android",
         color="#2458D8", date="v1.5.1", slug="narvyn",
         img="narvyn-cover", w=1920, h=1080, alt="Narvyn 应用界面"),
    dict(title="拾册", baseline="把整本教材，装进口袋。", category="Android",
         color="#2458D8", date="v3.5", slug="shice",
         img="shice-cover", w=1920, h=1080, alt="拾册应用界面"),
]

SIMPLE = [   # 图用 1920x1080 的卡片图（tools/make_home_cards.py），
               # 与卡片图框 1280/720 同比例，不再被裁掉一半宽度
    dict(title="瀑布流浏览", baseline="首页秒开，资源一眼看完", category="Narvyn",
         color="#2458D8", date="01", slug="narvyn",
         img="narvyncard1", w=1920, h=1080, alt="Narvyn 首页"),
    dict(title="分段多连接下载", baseline="断点续传，失败了接着下", category="Narvyn",
         color="#2458D8", date="02", slug="narvyn",
         img="narvyncard2", w=1920, h=1080, alt="Narvyn 下载中心"),
    dict(title="内置 Windows 模拟器", baseline="手机上直接跑 PC 程序", category="Narvyn",
         color="#2458D8", date="03", slug="narvyn",
         img="narvyncard3", w=1920, h=1080, alt="Narvyn 模拟器"),
    dict(title="五维组合筛选", baseline="学段、年级、学科、出版社联动", category="拾册",
         color="#2458D8", date="04", slug="shice",
         img="shicecard1", w=1920, h=1080, alt="拾册 筛选"),
    dict(title="详情页实时预览", baseline="下之前先看清每一页", category="拾册",
         color="#2458D8", date="05", slug="shice",
         img="shicecard2", w=1920, h=1080, alt="拾册 详情"),
    dict(title="自动合并 PDF", baseline="下完直接存进系统下载目录", category="拾册",
         color="#2458D8", date="06", slug="shice",
         img="shicecard3", w=1920, h=1080, alt="拾册 下载"),
]

DESC_TITLE = "怎么做的"
DESC_TEXT = "用 AI 写代码，把想法变成能用的软件。"
SKILLS = ["Vibe Coding", "AI 辅助开发", "需求拆解", "持续迭代"]
DESC_BTN_TITLE = "关于我"

EXPERTISES_TITLE = "两个软件"
EXPERTISES = [
    dict(title="Narvyn", color="#2458D8", img="narvyn-cover", w=1920, h=1080,
         desc=["内容聚合客户端", "瀑布流浏览", "分段多连接下载", "内置 Windows 模拟器", "解压即用", "看到就下，下完就玩"]),
    dict(title="拾册", color="#3B6FE0", img="shice-cover", w=1920, h=1080,
         desc=["教材库浏览", "教材 PDF 下载", "五维组合筛选", "详情页实时预览", "自动合并 PDF", "把整本教材，装进口袋"]),
    dict(title="Vibe Coding", color="#2458D8", img="narvynfeat1", w=1200, h=573,
         desc=["用 AI 写代码", "需求拆解", "代码生成", "自动化验证", "文档同步", "问题定位", "边用边改"]),
    dict(title="持续更新", color="#3B6FE0", img="shicefeat2", w=1200, h=573,
         desc=["问题发现了就修", "功能该加就加", "版本迭代", "两个软件都在更新", "下载站同步", "反馈跟进"]),
]
EXPERTISES_BTN = "了解更多"

AGENCY_TITLE = "关于我"
AGENCY_INTRO_TITLE = "关于我"
AGENCY_INTRO_TEXT = ("我是王祎。日常用 AI 写代码（Vibe Coding），"
                     "做了两个自己真正在用的安卓软件。")
AGENCY_YEAR = "2 个 App"
AGENCY_TEXTS = [
    ("做自己会用的东西。", "不做为了演示而做的功能，每个软件都是我自己每天在用的。"),
    ("把细节做到底。", "AI 写出来的代码，界面、动效、异常处理都要自己过一遍。"),
    ("持续迭代。", "软件一直在更新，问题发现了就修，功能该加就加。"),
]
AGENCY_BTN = "关于我"

CONTACT_TEXT = "有想法或者想聊聊，随时找我。"
CONTACT_BTN = "关于我"

ADDRESS = ["王祎", "Vibe Coding"]
COPYRIGHT = "王祎© 2026"

NAV = [
    dict(title="Narvyn", to={"name": "works-uid___fr", "params": {"uid": "narvyn"}}),
    dict(title="拾册", to={"name": "works-uid___fr", "params": {"uid": "shice"}}),
    dict(title="关于我", to={"name": "agency___fr"}),
    dict(title="GitHub", to=GITHUB, external=True),
]
SOCIALS = [dict(title="GitHub", to=GITHUB)]

AGENCY_IMGS = [
    ("narvyn-cover", 1920, 1080),
    ("shice-cover", 1920, 1080),
    ("narvynfeat1", 1200, 573),
    ("shicefeat2", 1200, h := 573),
]

# 站点界面文案（site-config.data.locales），原站是法语
LOCALES = {
    "address": "地址",
    "allFilters": "全部筛选",
    "back": "返回",
    "backToHome": "回到首页",
    "error404": "404 错误",
    "home": "首页",
    "mail": "邮箱",
    "ohNo": "哎呀！",
    "pageNotFound": "你要找的页面不存在。",
    "phone": "电话",
    "projects": "作品",
    "scrollDown": "向下滚动",
    "seeAllProjects": "全部作品",
    "seeExpertise": "了解更多",
    "seeProject": "查看项目",
    "skills": "能力",
    "validate": "确认",
}

# 原站 locales 的法语原文 -> 中文（HTML 文本节点与 app state 共用）
LOCALES_OLD = {
    "Adresse": "地址",
    "Tous les filtres": "全部筛选",
    "Retour": "返回",
    "Retour homepage": "回到首页",
    "Erreur 404": "404 错误",
    "Accueil": "首页",
    "Mail": "邮箱",
    "Oh no !": "哎呀！",
    "La page que vous cherchez ne semble pas exister.": "你要找的页面不存在。",
    "Téléphone": "电话",
    "Scrollez": "向下滚动",
    "Tous les projets": "全部作品",
    "Voir l'expertise": "了解更多",
    "Voir le projet": "查看项目",
    "Compétences": "能力",
    "Valider": "确认",
}

log = []


def note(msg):
    log.append(msg)
    print("  " + msg)


# ============================================================ devalue 辅助
def unwrap(d, ref):
    v = d[ref]
    if isinstance(v, list) and v and isinstance(v[0], str) and v[0] in {
            "Reactive", "ShallowReactive", "Ref", "ShallowRef", "EmptyRef",
            "EmptyShallowRef", "NuxtError", "Empty"}:
        return v[1]
    return ref


def val(d, ref):
    """索引 -> 实际值（不解引用容器内部）"""
    if isinstance(ref, int):
        return d[unwrap(d, ref)]
    return ref


def set_leaf(d, node, key, value):
    """写入字段值：新建节点 + 改引用，不覆盖原节点（避免污染共享引用者）"""
    if not isinstance(node, dict) or key not in node:
        return False
    node[key] = to_node(d, value)
    return True


def set_in(d, node, path, value):
    cur = node
    for k in path[:-1]:
        cur = val(d, cur[k])
    cur[path[-1]] = to_node(d, value)


def get_in(d, node, path):
    cur = node
    for k in path:
        cur = val(d, cur[k])
    return cur


def set_block_text(d, block, text):
    """portable text block -> 改第一个 span 的文本，删掉多余 span"""
    if not isinstance(block, dict) or "children" not in block:
        return
    arr = val(d, block["children"])
    if not isinstance(arr, list) or not arr:
        return
    span = val(d, arr[0])
    if isinstance(span, dict) and "text" in span:
        set_leaf(d, span, "text", text)
    del arr[1:]


# ============================================================ payload
def build_payload():
    p = load_payload(os.path.join(SRC, "_payload.json"))
    d = p.d
    made = unshare(d)
    note(f"解绑共享字符串节点 {made} 个（避免改一处污染另一处）")
    img_map = {}
    orig = {"featured": [], "simple": [], "expertises": [], "nav": [], "socials": []}

    # ---- hero
    p.set(["get-home-fr", "hero", "title"], HERO_TITLE)
    p.set(["get-home-fr", "hero", "text"], HERO_TEXT)
    note("hero 已改")

    # ---- featured
    feats = p.items(["get-home-fr", "projects", "featured"])
    feat_total = len(feats)
    for i, ref in enumerate(feats):
        node = val(d, ref)
        orig["featured"].append(dict(
            title=get_in(d, node, ["title"]),
            baseline=get_in(d, node, ["baseline"]),
            category=get_in(d, node, ["category"]),
            date=get_in(d, node, ["date"]),
            slug=get_in(d, node, ["slug", "current"]),
        ))
        if i < len(FEATURED):
            _apply_item(d, node, FEATURED[i], img_map)
    p.truncate(["get-home-fr", "projects", "featured"], len(FEATURED))
    note(f"featured {feat_total} -> {len(FEATURED)}")

    # ---- simple
    simples = p.items(["get-home-fr", "projects", "simple"])
    simple_total = len(simples)
    for i, ref in enumerate(simples):
        node = val(d, ref)
        orig["simple"].append(dict(
            title=get_in(d, node, ["title"]),
            baseline=get_in(d, node, ["baseline"]),
            category=get_in(d, node, ["category"]),
            date=get_in(d, node, ["date"]),
            slug=get_in(d, node, ["slug", "current"]),
        ))
        if i < len(SIMPLE):
            _apply_item(d, node, SIMPLE[i], img_map)
    p.truncate(["get-home-fr", "projects", "simple"], len(SIMPLE))
    note(f"simple {simple_total} -> {len(SIMPLE)}")

    # ---- projectsDesc
    desc = p.node(["get-home-fr", "projectsDesc"])[1]
    orig["desc"] = dict(
        title=get_in(d, desc, ["title"]),
        text=get_in(d, desc, ["text"]),
        btn=get_in(d, desc, ["button", "title"]),
    )
    p.set(["get-home-fr", "projectsDesc", "title"], DESC_TITLE)
    p.set(["get-home-fr", "projectsDesc", "text"], DESC_TEXT)
    skills = p.items(["get-home-fr", "projectsDesc", "skills"])
    orig["skills"] = [val(d, get_in(d, val(d, r), ["text"])) for r in skills]
    for i, s in enumerate(SKILLS):
        if i < len(skills):
            set_leaf(d, val(d, skills[i]), "text", s)
    p.truncate(["get-home-fr", "projectsDesc", "skills"], len(SKILLS))
    btn = get_in(d, desc, ["button"])
    if isinstance(btn, dict):
        set_leaf(d, btn, "title", DESC_BTN_TITLE)
        set_leaf(d, btn, "to", {"name": "agency___fr"})
    note(f"projectsDesc 已改，skills {len(skills)} -> {len(SKILLS)}")

    # ---- expertises
    exp_root = p.node(["get-home-fr", "expertises"])[1]
    orig["expertises_title"] = get_in(d, exp_root, ["title"])
    try:
        set_leaf(d, exp_root, "title", EXPERTISES_TITLE)
    except Exception:
        pass
    exps = p.items(["get-home-fr", "expertises", "list"])
    exp_total = len(exps)
    for i, ref in enumerate(exps):
        node = val(d, ref)
        lst = get_in(d, node, ["listDescription"]) if "listDescription" in node else []
        orig["expertises"].append(dict(
            title=get_in(d, node, ["title"]) if "title" in node else "",
            desc=[val(d, x) for x in lst] if isinstance(lst, list) else [],
        ))
        if i < len(EXPERTISES):
            _apply_expertise(d, node, EXPERTISES[i], img_map)
    p.truncate(["get-home-fr", "expertises", "list"], len(EXPERTISES))
    note(f"expertises {exp_total} -> {len(EXPERTISES)}")

    # ---- awards 置空（必须走 to_node：devalue 对象成员只能是索引，
    #      裸 None / True / 字符串会让客户端 parse 报 "Invalid input"，水合直接失败）
    p.node(["get-home-fr"])[1]["awards"] = to_node(d, None)
    note("awards 置空")

    # ---- agency
    ag = p.node(["get-home-fr", "agency"])[1]
    intro0 = get_in(d, ag, ["intro"])

    def _block_text(blk):
        """portable text block -> 第一个 span 的文本"""
        if not isinstance(blk, dict) or "children" not in blk:
            return ""
        ch = val(d, blk["children"])
        if not isinstance(ch, list) or not ch:
            return ""
        sp = val(d, ch[0])
        return get_in(d, sp, ["text"]) if isinstance(sp, dict) and "text" in sp else ""

    intro_arr = val(d, intro0["text"]) if "text" in intro0 else []
    intro_text = _block_text(val(d, intro_arr[0])) if isinstance(intro_arr, list) and intro_arr else ""
    intro_btn_node = get_in(d, intro0, ["button"])
    intro_btn = get_in(d, intro_btn_node, ["title"]) if isinstance(intro_btn_node, dict) else ""
    ag_texts = []
    for r in val(d, ag["texts"]):
        n_ = val(d, r)
        arr_ = val(d, n_["text"]) if isinstance(n_, dict) and "text" in n_ else []
        body_ = _block_text(val(d, arr_[0])) if isinstance(arr_, list) and arr_ else ""
        ag_texts.append((get_in(d, n_, ["title"]), body_))

    orig["agency"] = dict(title=get_in(d, ag, ["title"]),
                          intro_title=get_in(d, ag, ["intro", "title"]),
                          intro_text=intro_text,
                          intro_btn=intro_btn,
                          texts=ag_texts,
                          startDate=get_in(d, ag, ["startDate"]))
    set_leaf(d, ag, "title", AGENCY_TITLE)
    intro = get_in(d, ag, ["intro"])
    set_leaf(d, intro, "title", AGENCY_INTRO_TITLE)
    arr = val(d, intro["text"])
    if isinstance(arr, list) and arr:
        set_block_text(d, val(d, arr[0]), AGENCY_INTRO_TEXT)
        del arr[1:]
    ibtn = get_in(d, intro, ["button"])
    if isinstance(ibtn, dict):
        set_leaf(d, ibtn, "title", AGENCY_BTN)
        set_leaf(d, ibtn, "to", {"name": "agency___fr"})
    set_leaf(d, ag, "startDate", AGENCY_YEAR)
    imgs = val(d, ag["images"])
    for i, (nid, w, h) in enumerate(AGENCY_IMGS):
        if i < len(imgs):
            _apply_picture(d, val(d, imgs[i]), nid, w, h, img_map)
    texts = val(d, ag["texts"])
    for i, (t, body) in enumerate(AGENCY_TEXTS):
        if i < len(texts):
            node = val(d, texts[i])
            set_leaf(d, node, "title", t)
            arr2 = val(d, node["text"])
            if isinstance(arr2, list) and arr2:
                set_block_text(d, val(d, arr2[0]), body)
                del arr2[1:]
    note("agency -> 关于我")

    # ---- contact
    ct = p.node(["get-home-fr", "contact"])[1]
    orig["contact"] = dict(text=get_in(d, ct, ["text"]),
                           btn=get_in(d, ct, ["button", "title"]))
    set_leaf(d, ct, "text", CONTACT_TEXT)
    cbtn = get_in(d, ct, ["button"])
    if isinstance(cbtn, dict):
        set_leaf(d, cbtn, "title", CONTACT_BTN)
        set_leaf(d, cbtn, "to", {"name": "agency___fr"})
    note("contact 已改")

    # ---- seo
    p.set(["get-home-fr", "seo", "title"], SEO_TITLE)
    p.set(["get-home-fr", "seo", "description"], SEO_DESC)
    p.set(["get-home-fr", "seo", "image", "url"],
          "/cdn.sanity.io/images/zvxprgaj/production/narvyn-cover-1920x1080.webp")
    note("seo 已改")

    # ---- site-config
    _build_config(d, p, orig)

    # 清理未被引用的原站品牌字符串（awards 等已置空区块残留）
    cleaned = 0
    for i, x in enumerate(d):
        if not isinstance(x, str) or not x:
            continue
        low = x.lower()
        if x.startswith("GTM-"):
            d[i] = ""
        elif "@" in x and "akaru" in low:
            d[i] = ""                       # 原站邮箱
        elif re.match(r"^0\d[\d\s]{6,}$", x):
            d[i] = ""                       # 原站电话
        elif "google.com/maps" in low:
            d[i] = GITHUB
        elif x.startswith(("http", "/cdn", "image-")):
            if re.search(r"akaru|agence|lyon", low):
                d[i] = GITHUB
            else:
                continue
        elif re.search(r"akaru|agence|lyon", low):
            d[i] = BRAND                    # 残留的法语 alt / 描述
        else:
            continue
        cleaned += 1
    note(f"payload 品牌字符串清理 {cleaned} 处")
    note(f"payload 孤立节点清空 {blank_orphans(d)} 个（被删奖项区块的原站数据）")

    p.dump(os.path.join(DST, "_payload.json"))
    return img_map, orig


def _apply_item(d, node, spec, img_map):
    for key in ("title", "baseline", "category", "color", "date"):
        set_leaf(d, node, key, spec[key])
    if "slug" in node:
        set_in(d, node, ["slug", "current"], spec["slug"])
    if "image" in node:
        _apply_image(d, node, spec["img"], spec["w"], spec["h"], spec["alt"], img_map)


def _apply_expertise(d, node, spec, img_map):
    set_leaf(d, node, "title", spec["title"])
    set_leaf(d, node, "color", spec["color"])
    if "image" in node:
        _apply_image(d, node, spec["img"], spec["w"], spec["h"], spec["title"], img_map)
    if "listDescription" in node:
        arr = val(d, node["listDescription"])
        if isinstance(arr, list):
            for i, t in enumerate(spec["desc"]):
                if i < len(arr):
                    arr[i] = to_node(d, t)
            del arr[len(spec["desc"]):]
    if "shortDesc" in node:
        arr = val(d, node["shortDesc"])
        if isinstance(arr, list):
            for i, t in enumerate(spec["desc"]):
                if i < len(arr):
                    set_block_text(d, val(d, arr[i]), t)
            del arr[len(spec["desc"]):]


def _apply_image(d, node, nid, w, h, alt, img_map):
    img = val(d, node["image"])
    old = val(d, img.get("url")) if "url" in img else ""
    m = REF_RE.search(old or "")
    if m:
        img_map[m.group(1)] = (nid, w, h)
    if "url" in img:
        set_leaf(d, img, "url", f"image-{nid}-{w}x{h}-webp")
    if "alt" in img:
        set_leaf(d, img, "alt", alt)
    if "dimensions" in img:
        dim = val(d, img["dimensions"])
        if isinstance(dim, dict):
            set_leaf(d, dim, "width", w)
            set_leaf(d, dim, "height", h)
            set_leaf(d, dim, "aspectRatio", round(w / h, 6))
    if "lqip" in img:
        set_leaf(d, img, "lqip", make_lqip(nid, w, h))


def _apply_picture(d, node, nid, w, h, img_map):
    if isinstance(node, dict) and "image" in node:
        _apply_image(d, node, nid, w, h, "", img_map)


def _build_config(d, p, orig):
    base = ["sanity-8xXmCaiUy-Kv4OSHw1_UdFV4XSzFLmn-7BIYHlTKtz4", "data"]

    links = p.items(base + ["header", "links"])
    for i, ref in enumerate(links):
        node = val(d, ref)
        orig["nav"].append(dict(title=get_in(d, node, ["title"]),
                                href=_link_href(d, get_in(d, node, ["to"]))))
        if i < len(NAV):
            _apply_link(d, node, NAV[i])
    p.truncate(base + ["header", "links"], len(NAV))
    note(f"导航 {len(links)} -> {len(NAV)}")

    slinks = p.items(base + ["socials", "links"])
    for i, ref in enumerate(slinks):
        node = val(d, ref)
        orig["socials"].append(dict(title=get_in(d, node, ["title"]),
                                    href=_link_href(d, get_in(d, node, ["to"]))))
        if i < len(SOCIALS):
            _apply_link(d, node, SOCIALS[i])
    p.truncate(base + ["socials", "links"], len(SOCIALS))
    note(f"社交 {len(slinks)} -> {len(SOCIALS)}")

    addr = p.items(base + ["contact", "address"])
    orig["address"] = []
    for i, ref in enumerate(addr):
        blk = val(d, ref)
        arr = val(d, blk["children"]) if isinstance(blk, dict) and "children" in blk else []
        if isinstance(arr, list) and arr:
            orig["address"].append(get_in(d, val(d, arr[0]), ["text"]))
        if i < len(ADDRESS):
            set_block_text(d, blk, ADDRESS[i])
    p.truncate(base + ["contact", "address"], len(ADDRESS))
    orig["mails"] = [val(d, x) for x in p.items(base + ["contact", "mails"])]
    orig["phones"] = [val(d, x) for x in p.items(base + ["contact", "phoneNumbers"])]
    p.truncate(base + ["contact", "mails"], 0)
    p.truncate(base + ["contact", "phoneNumbers"], 0)
    note("联系信息：地址改写，邮箱/电话清空")

    foot = p.node(base + ["footer"])[1]
    orig["copyright"] = get_in(d, foot, ["copyright"])
    set_leaf(d, foot, "copyright", COPYRIGHT)
    flinks = p.items(base + ["footer", "links"])
    orig["footer_links"] = [get_in(d, val(d, r), ["title"]) for r in flinks]
    p.truncate(base + ["footer", "links"], 0)
    note("页脚已改")

    # ---- slugs 清空：已确认全站没有任何组件读取（G 只出现在 GROQ 与 store 赋值），
    #      留着会带出一堆原站法语 slug（entreautre-agence-design / mentions-legales 等）
    try:
        for key in ("projects", "experises", "pages"):
            p.truncate(base + ["slugs", key], 0)
        note("slugs 清空")
    except Exception as e:
        note(f"slugs 跳过: {e}")

    # ---- locales 界面文案中文化
    try:
        loc = p.node(base + ["locales"])[1]
        n_loc = 0
        for k, v in LOCALES.items():
            if isinstance(loc, dict) and k in loc:
                set_leaf(d, loc, k, v)
                n_loc += 1
        note(f"locales 界面文案中文化 {n_loc} 项")
    except Exception as e:
        note(f"locales 跳过: {e}")

    try:
        p.set(base + ["seo", "title"], SEO_TITLE)
        p.set(base + ["seo", "description"], SEO_DESC)
        p.set(base + ["seo", "image", "url"], OUR_OG)
        note("site-config seo 已改")
    except Exception as e:
        note(f"site-config seo 跳过: {e}")

    try:
        p.set(base + ["gtm_id"], "")
    except Exception:
        pass
    # 导航悬停视频：原站是 Mux 视频。换成「假 Mux 资产 + 自有封面」，
    # 既不请求外网，又保住组件算出的宽高变量（需配合 patch_chunks.py）
    try:
        p.set(base + ["header", "video"], NAV_VIDEO)
        note("导航视频：换成自有封面，不请求外网")
    except Exception as e:
        note(f"导航视频跳过: {e}")


def _link_href(d, to):
    """把 payload 的 to 结构解析成 URL（用于 HTML 侧替换）。

    to 的成员是索引，必须先解引用才能拿到路由名。
    """
    if isinstance(to, str):
        return to
    if isinstance(to, dict):
        name = val(d, to.get("name"))
        params = val(d, to.get("params")) if "params" in to else None
        if name == "works":
            return "/projets/"
        if name == "expertises":
            return "/expertises/"
        if name == "agency":
            return "/agence-web-lyon/"
        if name == "contact":
            return "/contact/"
        if name == "uid" and isinstance(params, dict):
            uid = val(d, params.get("uid"))
            return f"/{uid}/"
    return "/"


def _apply_link(d, node, spec):
    set_leaf(d, node, "title", spec["title"])
    if spec.get("external"):
        node["external"] = to_node(d, True)
        node["target"] = to_node(d, "_blank")
        set_leaf(d, node, "to", spec["to"])
        node.pop("parentDocument", None)
    else:
        node.pop("external", None)
        node.pop("target", None)
        set_leaf(d, node, "to", spec["to"])


def _spec_href(spec):
    if spec.get("external"):
        return spec["to"]
    to = spec["to"]
    if to.get("name") == "works-uid___fr":
        return f"/apps/{to['params']['uid']}/"
    if to.get("name") == "agency___fr":
        return "/about/"
    return "/"


# ============================================================ HTML
def items_of(html, cls_exact):
    """返回所有 <div class="cls_exact..."> 的起始位置"""
    pat = re.compile(r'<div class="' + re.escape(cls_exact) + r'(?: [^\"]*)?"')
    return [m.start() for m in pat.finditer(html)]


def keep_n(html, cls_exact, n):
    starts = items_of(html, cls_exact)
    removed = 0
    for s in reversed(starts[n:]):
        e = block_end(html, s)
        if e > 0:
            html = html[:s] + html[e:]
            removed += 1
    return html, removed, len(starts)


def block_span(html, cls_exact, nth=0):
    """第 nth 个 class 块的 (start, end)"""
    starts = items_of(html, cls_exact)
    if nth >= len(starts):
        return None
    s = starts[nth]
    return s, block_end(html, s)


def sub_re_in(html, span, pattern, repl):
    """在 (start, end) 区间内做正则替换"""
    if not span:
        return html, 0
    s, e = span
    seg, n = re.subn(pattern, repl, html[s:e])
    return html[:s] + seg + html[e:], n


def sub_text_all(html, old, new, span=None):
    """区间内全部替换（原样 + 实体两种写法）。

    注意：buildlib.sub_text 在区间内默认只替换第一处（count=1），
    卡片里同一文案出现多次时必须用这个。
    """
    total = 0
    for o, n in ((old, new), (esc(old), esc(new))):
        if span:
            html, c = sub_in(html, span, o, n, count=-1)
        else:
            c = html.count(o)
            if c:
                html = html.replace(o, n)
        total += c
    return html, total


def sub_text_full(html, old, new, span=None):
    """优先按原样（含首尾空格）替换。

    之前按 strip() 后的原文替换，原文自带的尾空格会留在 SSR 里，
    与 payload（无尾空格）不一致 → Vue 水合报 textContent mismatch。
    """
    html, c = sub_text_all(html, old, new, span)
    if c == 0 and old.strip() != old:
        html, c = sub_text_all(html, old.strip(), new, span)
    return html, c


def sub_node(html, old, new, span=None):
    """只替换文本节点（>old<）。

    「Projets」「Expertises」这类词同时是 class 名的子串
    （HomeProjectsDesc / HomeExpertises），直接替换会把 class 改坏。
    """
    return sub_in(html, span, f">{old}<", f">{new}<", count=-1)


def sub_any(html, old, new, span=None):
    """同时尝试原样与 HTML 实体两种写法（Vue SSR 会把 ' 写成 &#39;）"""
    total = 0
    for o in (old, old.replace("'", "&#39;"), old.replace('"', "&quot;")):
        html, c = sub_text_all(html, o, new, span)
        total += c
    return html, total


def nav_to(spec):
    """NAV 里的 to -> app state / payload 用的路由对象"""
    to = spec["to"]
    if isinstance(to, str):
        return to
    if "params" in to:
        return {"name": to["name"], "params": {"uid": to["params"]["uid"]}}
    return {"name": to["name"]}


SOCIAL_OLD = ["Instagram", "linkedin", "Twitter", "facebook"]
SOCIAL_URL_RE = re.compile(
    r"https?://(?:www\.)?(?:instagram\.com|linkedin\.com|twitter\.com|facebook\.com)/[^\s\"',]*")
OUR_OG = "/cdn.sanity.io/images/zvxprgaj/production/narvyn-cover-1920x1080.webp"
NAV_POSTER = "/cdn.sanity.io/images/zvxprgaj/production/narvyn-cover-1920x1080.webp"

# 导航悬停视频：原站是 Mux 视频，我们没有自己的视频。
# 保留一个「假」Mux 资产，只为了让组件算出的宽高变量保持 1280 / 720
# （否则水合后 style 会变成 "undefined / undefined"，布局塌掉）；
# static_renditions.status 不是 ready，appendVideo() 不会设 src，不会请求外网。
# 封面走 posterImage（需 patch_chunks.py 的 posterImage 补丁）。
NAV_VIDEO = {
    "_type": "settings",
    "posterImage": {"url": NAV_POSTER, "alt": "王祎 · 软件作品集"},
    "video": {"muxVideo": {
        "_type": "mux.video",
        "asset": {
            "_type": "mux.videoAsset",
            "playbackId": "local",
            "data": {
                "tracks": [{"type": "video", "max_width": 1280, "max_height": 720}],
                "static_renditions": {"status": "not_ready", "files": []},
            },
        },
    }},
}
SEO_OLD_DESC = ("Akaru est une agence web basée à Lyon, spécialiste en web design et "
                "création de site internet sur-mesure. Nous proposons des sites vitrines "
                "et e-commerces personnalisés et sur-mesure.")
SEO_OLD_TITLE = "Agence web lyon : Création de site internet sur-mesure et personnalisé."


def fix_socials_dom(h):
    """把 DOM 里所有社交链接（导航联系区 / hero / 页脚）统一换成 GitHub"""
    n = 0
    pat = re.compile(
        r'(<a\b[^>]*class="[^"]*(?:InfosContact-social|HomeHero-socialLink)[^"]*"[^>]*>)(.*?)(</a>)',
        re.S)
    def repl(m):
        nonlocal n
        head, body, tail = m.group(1), m.group(2), m.group(3)
        head = re.sub(r'href="[^"]*"', f'href="{GITHUB}"', head)
        head = re.sub(r'title="[^"]*"', 'title="GitHub"', head)
        body = re.sub(r'<!--\[-->.*?<!--\]-->', '<!--[-->GitHub<!--]-->', body, flags=re.S)
        n += 1
        return head + body + tail
    return pat.sub(repl, h), n


def fix_nuxt_data_legacy(h, img_map):
    """【已废弃，保留备查】旧版直接在整份 HTML 上改内联数据，会被全局替换误伤。
    现由 fix_nuxt_data_raw 取代（先取出、再结构化改写、最后回填）。"""
    m = re.search(r'(<script[^>]*id="__NUXT_DATA__"[^>]*>)(.*?)(</script>)', h, re.S)
    if not m:
        return h, 0
    try:
        data = json.loads(m.group(2))
    except Exception as e:
        note(f"__NUXT_DATA__ 解析失败: {e}")
        return h, 0
    unshare(data)
    changed = 0
    for i, x in enumerate(data):
        if not isinstance(x, str):
            continue
        nx = x
        if nx == SEO_OLD_DESC:
            nx = SEO_DESC
        elif nx == SEO_OLD_TITLE:
            nx = SEO_TITLE
        if SOCIAL_URL_RE.search(nx):
            nx = SOCIAL_URL_RE.sub(GITHUB, nx)
        if nx in SOCIAL_OLD:
            nx = "GitHub"
        nx = map_images(nx, img_map, {})
        nx = nx.replace("Akaru", BRAND)
        for t in ("9 quai André Lassagne", "69001 Lyon", "France",
                  "contact@akaru.fr", "job@akaru.fr", "04 82 33 85 10",
                  "Mentions légales"):
            if t in nx:
                nx = nx.replace(t, "")
        if "akaru" in nx.lower() and nx.startswith(("http", "/cdn")):
            nx = GITHUB
        if nx.startswith("GTM-"):
            nx = ""
        if nx != x:
            data[i] = nx
            changed += 1
    out = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return h[:m.start(2)] + out + h[m.end(2):], changed


def fix_nuxt_data_raw(raw, img_map, path=None):
    """改写 HTML 内联的 __NUXT_DATA__（app state：导航 / 社交 / 联系 / locales / seo）。

    必须在任何全局文本替换之前取出：否则「Akaru → 王祎」这类替换会先把整串
    SEO 文案改坏，后面按原文就再也匹配不上（上一版就是这么漏掉残留的）。
    结构化改写为主，字符串清扫只做兜底。
    """
    try:
        data = json.loads(raw)
    except Exception as e:
        note(f"__NUXT_DATA__ 解析失败: {e}")
        return raw, 0

    SPECIAL = {"Reactive", "ShallowReactive", "Ref", "ShallowRef",
               "EmptyRef", "EmptyShallowRef", "NuxtError", "Empty"}

    def V(ref, _depth=0):
        """解引用。app state 里 header / footer / socials 是双层包裹
        （["Ref", n] -> ["Reactive", n] -> dict），只剥一层会拿到 list，
        结构化改写会被 isinstype(dict) 判断整段跳过。"""
        if isinstance(ref, int) and 0 <= ref < len(data) and _depth < 6:
            v = data[ref]
            if isinstance(v, list) and v and isinstance(v[0], str) and v[0] in SPECIAL:
                inner = v[1]
                if isinstance(inner, int):
                    return V(inner, _depth + 1)
                return inner
            return v
        return ref

    changed = 0

    # ---- 找到 pinia settingsStore（含 header / locales / seo 的那个字典）
    store = None
    for x in data:
        if isinstance(x, dict) and "header" in x and "locales" in x and "seo" in x:
            store = x
            break
    if store is None:
        note("__NUXT_DATA__ 未找到 settingsStore，只做字符串清扫")
    else:
        # 导航
        header = V(store.get("header"))
        links = V(header.get("links")) if isinstance(header, dict) else None
        if isinstance(links, list):
            for i, ref in enumerate(links[:len(NAV)]):
                node = V(ref)
                if not isinstance(node, dict):
                    continue
                node["title"] = to_node(data, NAV[i]["title"])
                if NAV[i].get("external"):
                    node["external"] = to_node(data, True)
                    node["target"] = to_node(data, "_blank")
                    node["to"] = to_node(data, NAV[i]["to"])
                    node.pop("parentDocument", None)
                else:
                    node.pop("external", None)
                    node.pop("target", None)
                    node["to"] = to_node(data, nav_to(NAV[i]))
                changed += 1
            del links[len(NAV):]
        # 导航悬停视频：假 Mux 资产 + 自有封面（不请求外网）
        if isinstance(header, dict) and "video" in header:
            header["video"] = to_node(data, NAV_VIDEO)
            changed += 1
        # 社交
        socials = V(store.get("socials"))
        slinks = V(socials.get("links")) if isinstance(socials, dict) else None
        if isinstance(slinks, list):
            for i, ref in enumerate(slinks[:len(SOCIALS)]):
                node = V(ref)
                if isinstance(node, dict):
                    node["title"] = to_node(data, SOCIALS[i]["title"])
                    node["to"] = to_node(data, SOCIALS[i]["to"])
                    node["external"] = to_node(data, True)
                    node["target"] = to_node(data, "_blank")
                    changed += 1
            del slinks[len(SOCIALS):]
        # 联系：地址 / 邮箱 / 电话
        contact = V(store.get("contact"))
        if isinstance(contact, dict):
            addr = V(contact.get("address"))
            if isinstance(addr, list):
                for i, ref in enumerate(addr[:len(ADDRESS)]):
                    blk = V(ref)
                    if isinstance(blk, dict) and "children" in blk:
                        ch = V(blk["children"])
                        if isinstance(ch, list) and ch:
                            sp = V(ch[0])
                            if isinstance(sp, dict) and "text" in sp:
                                sp["text"] = to_node(data, ADDRESS[i])
                            del ch[1:]
                del addr[len(ADDRESS):]
                changed += 1
            for key in ("mails", "phoneNumbers"):
                arr = V(contact.get(key))
                if isinstance(arr, list):
                    del arr[:]
                    changed += 1
        # 页脚：法律页我们没有，链接清空（否则水合会把空链接加回来）
        footer = V(store.get("footer"))
        if isinstance(footer, dict):
            flinks = V(footer.get("links"))
            if isinstance(flinks, list):
                del flinks[:]
                changed += 1
            footer["copyright"] = to_node(data, COPYRIGHT)
        # i18n 站点名
        for x in data:
            if isinstance(x, dict) and "name" in x and "defaultLocale" in x and "trailingSlash" in x:
                if isinstance(V(x.get("name")), str):
                    x["name"] = to_node(data, BRAND)
                    changed += 1
                break
        # slugs 清空（无组件读取）
        slugs = V(store.get("slugs"))
        if isinstance(slugs, dict):
            for key in ("projects", "experises", "pages"):
                arr = V(slugs.get(key))
                if isinstance(arr, list):
                    del arr[:]
                    changed += 1
        # locales
        loc = V(store.get("locales"))
        if isinstance(loc, dict):
            for k, v in LOCALES.items():
                if k in loc:
                    loc[k] = to_node(data, v)
                    changed += 1
        # seo
        seo = V(store.get("seo"))
        if isinstance(seo, dict):
            seo["title"] = to_node(data, SEO_TITLE)
            seo["description"] = to_node(data, SEO_DESC)
            img = V(seo.get("image"))
            if isinstance(img, dict) and "url" in img:
                img["url"] = to_node(data, OUR_OG)
            changed += 1
        # GTM
        if "gtmId" in store:
            store["gtmId"] = to_node(data, "")
            changed += 1

    # ---- 兜底：全表字符串清扫（未引用到的原站残留）
    for i, x in enumerate(data):
        if not isinstance(x, str) or not x:
            continue
        nx = x
        if nx in LOCALES_OLD:
            nx = LOCALES_OLD[nx]
        if SOCIAL_URL_RE.search(nx):
            nx = SOCIAL_URL_RE.sub(GITHUB, nx)
        if nx in SOCIAL_OLD:
            nx = "GitHub"
        nx = map_images(nx, img_map, {})
        low = nx.lower()
        if nx.startswith("GTM-"):
            nx = ""
        elif "@" in nx and "akaru" in low:
            nx = ""
        elif re.match(r"^0\d[\d\s]{6,}$", nx):
            nx = ""
        elif "google.com/maps" in low:
            nx = GITHUB
        elif re.search(r"akaru|agence|lyon", low):
            nx = GITHUB if nx.startswith(("http", "/cdn", "image-")) else BRAND
        if nx != x:
            data[i] = nx
            changed += 1

    # 🔴 path 字段必须最后写：它原来含「agence」（/agence-web-lyon/），
    #    会被上面的品牌清扫改成「王祎」，客户端就以为当前路径是「王祎」，
    #    直接跳到 /about/王祎 → 404（实测踩过）。
    if path and isinstance(data[0], dict) and "path" in data[0]:
        data[0]["path"] = to_node(data, path)
        changed += 1

    out = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return out, changed


def build_html(img_map, orig):
    h = open(os.path.join(SRC, "index.html"), encoding="utf-8").read()

    # ---- 先把内联 __NUXT_DATA__ 挖出来：后面的全局文本替换会误伤它
    m = re.search(r'(<script[^>]*id="__NUXT_DATA__"[^>]*>)(.*?)(</script>)', h, re.S)
    nuxt_open, nuxt_raw, nuxt_close = m.group(1), m.group(2), m.group(3)
    NUXT_HOLE = "\x00NUXT_DATA_HOLE\x00"
    h = h[:m.start()] + NUXT_HOLE + h[m.end():]

    # ---- head
    h = re.sub(r'<html\s+lang="[^"]*"', '<html lang="zh-CN"', h, count=1)
    h, n1 = re.subn(r'<link[^>]*href="/__blocked__/gtm\.js[^>]*>', "", h)
    h, n2 = re.subn(r'<link[^>]*rel="alternate"[^>]*>', "", h)
    h, n3 = re.subn(r'<link[^>]*id="i18n-[^"]*"[^>]*>', "", h)
    h = re.sub(r"<title>.*?</title>", f"<title>{SEO_TITLE}</title>", h, count=1)
    for attr, val_ in (('name="description"', SEO_DESC),
                       ('property="og:description"', SEO_DESC),
                       ('name="twitter:description"', SEO_DESC),
                       ('property="og:title"', SEO_TITLE),
                       ('name="twitter:title"', SEO_TITLE),
                       ('property="og:site_name"', SEO_TITLE)):
        h = re.sub(r'(<meta ' + re.escape(attr) + r' content=")[^"]*(")',
                   lambda m, v=val_: m.group(1) + v + m.group(2), h, count=1)
    h = re.sub(r'(<meta property="og:image" content=")[^"]*(")',
               lambda m: m.group(1) + OUR_OG + m.group(2), h)
    h = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")',
               lambda m: m.group(1) + OUR_OG + m.group(2), h)
    h, ns = fix_socials_dom(h)
    note(f"head: lang/标题/描述/og图 已改，删 GTM({n1}) alternate({n2}) i18n({n3})，社交链接 {ns} 组")

    # ---- 导航 4 项 + hero 菜单 4 项
    for cls, label in (("TheNavigation-item", "导航"), ("HomeHeroMenu-item", "hero菜单")):
        pat = re.compile(r'<(?:li|a) class="[^"]*' + cls + r'[^"]*"')
        note(f"{label}: {len(pat.findall(h))} 项")
        for i, spec in enumerate(NAV):
            # 每次替换都会改变字符串长度，必须重新定位，否则后续项全部错位
            starts = [m.start() for m in pat.finditer(h)]
            if i >= len(starts) or i >= len(orig["nav"]):
                break
            s = starts[i]
            e = h.find("</li>", s)
            if e < 0:
                e = h.find("</a>", s)
            span = (s, e)
            o = orig["nav"][i]
            h, _ = sub_in(h, span, f'title="{o["title"]}"', f'title="{spec["title"]}"')
            h, _ = sub_node(h, o["title"], spec["title"], span)
            h, _ = sub_in(h, span, f'href="{o["href"]}"', f'href="{_spec_href(spec)}"', count=-1)

    # ---- hero 文案
    h, c = sub_text(h, "Akaru, agence web creative à lyon", HERO_TITLE)
    h = re.sub(r'(<p class="SplitText AnimatedSplitText --anim-text HomeHero-textText[^"]*"[^>]*>)(.*?)(</p>)',
               lambda m: m.group(1) + f"<span>{HERO_TEXT}</span>" + m.group(3),
               h, count=1, flags=re.S)
    note(f"hero 标题 {c} 处，简介已改")

    # ---- featured
    h, removed, total = keep_n(h, "HomeFeaturedProjectItem", len(FEATURED))
    note(f"featured: HTML {total} 个，删 {removed} 个")
    for i, spec in enumerate(FEATURED):
        span = nth_item(h, "HomeFeaturedProjectItem", i)
        if not span or i >= len(orig["featured"]):
            continue
        o = orig["featured"][i]
        for key in ("title", "baseline", "category", "date"):
            h, _ = sub_text_all(h, o[key], spec[key], span)
        h, _ = sub_in(h, span, f'href="/projets/{o["slug"]}/"', f'href="/apps/{spec["slug"]}/"', count=-1)
        # 图片按 spec 定稿：HTML 这边是按原站图片 hash 映射的，
        # 原站同一个 hash 被两个槽位共用时会和 payload 里的 spec 不一致
        # （第 6 张卡片原本 SSR 写的是 shice-cover，payload 里是 shicefeat3）。
        h, _ = sub_re_in(h, span, r"(production/)[A-Za-z0-9_.-]*?\.webp",
                         r"\g<1>" + f"{spec['img']}-{spec['w']}x{spec['h']}.webp")

    # ---- simple（只匹配真实 item）
    h, removed, total = keep_n(h, "HomeProjectItem HomeProjects-item", len(SIMPLE))
    note(f"simple: HTML {total} 个，删 {removed} 个")
    for i, spec in enumerate(SIMPLE):
        span = nth_item(h, "HomeProjectItem HomeProjects-item", i)
        if not span or i >= len(orig["simple"]):
            continue
        o = orig["simple"][i]
        for key in ("title", "category", "date"):
            h, _ = sub_text_all(h, o[key], spec[key], span)
        h, _ = sub_in(h, span, f'href="/projets/{o["slug"]}/"', f'href="/apps/{spec["slug"]}/"', count=-1)
        h, _ = sub_re_in(h, span, r"(production/)[A-Za-z0-9_.-]*?\.webp",
                         r"\g<1>" + f"{spec['img']}-{spec['w']}x{spec['h']}.webp")

    # ---- expertises
    h, removed, total = keep_n(h, "HomeExpertisesItem", len(EXPERTISES))
    note(f"expertises: HTML {total} 个，删 {removed} 个")
    for i, spec in enumerate(EXPERTISES):
        span = nth_item(h, "HomeExpertisesItem", i)
        if not span or i >= len(orig["expertises"]):
            continue
        o = orig["expertises"][i]
        if o["title"]:
            h, _ = sub_text_all(h, o["title"], spec["title"], span)
        for j, t in enumerate(spec["desc"]):
            if j < len(o["desc"]):
                h, _ = sub_text_all(h, o["desc"][j], t, span)
        h, _ = sub_any(h, "Voir l'expertise", EXPERTISES_BTN, span)
        h, _ = sub_re_in(h, span, r'href="/expertises/[^"]*"', 'href="/about/"')

    # ---- 专长导航（桌面端左侧 01-05 列表）：与列表同步成 4 项
    h, removed, total = keep_n(h, "HomeExpertises-navItem", len(EXPERTISES))
    note(f"专长导航: HTML {total} 个，删 {removed} 个")
    for i, spec in enumerate(EXPERTISES):
        span = nth_item(h, "HomeExpertises-navItem", i)
        if span and i < len(orig["expertises"]) and orig["expertises"][i]["title"]:
            h, _ = sub_text_all(h, orig["expertises"][i]["title"], spec["title"], span)

    # ---- 专长区块大标题（HomeExpertises-headTitle）
    head_span = block_span(h, "HomeExpertises-head")
    if head_span and orig.get("expertises_title"):
        h, c = sub_node(h, orig["expertises_title"], EXPERTISES_TITLE, head_span)
        note(f"专长区块标题替换 {c} 处")

    # ---- projectsDesc：标题 / 正文 / 能力列表（payload 已改，SSR 文本也要同步）
    desc_span = block_span(h, "HomeProjectsDesc-content")
    if desc_span:
        o = orig["desc"]
        h, _ = sub_node(h, o["title"], DESC_TITLE, desc_span)
        if o.get("text"):
            h, _ = sub_text_full(h, o["text"], DESC_TEXT, desc_span)
        for i, s in enumerate(SKILLS):
            if i < len(orig.get("skills", [])):
                h, _ = sub_text_all(h, orig["skills"][i], s, desc_span)
        h, _ = sub_re_in(h, desc_span, r'href="/expertises/[^"]*"', 'href="/about/"')
        note("projectsDesc 标题/正文/能力已同步")

    # ---- agency：简介正文 / 按钮 / 三条理念（SSR 文本同步）
    ag_span = block_span(h, "HomeAgency")
    if ag_span:
        o = orig["agency"]
        if o.get("intro_text"):
            h, _ = sub_text_full(h, o["intro_text"], AGENCY_INTRO_TEXT, ag_span)
        if o.get("intro_btn"):
            h, _ = sub_any(h, o["intro_btn"], AGENCY_BTN, ag_span)
            h, _ = sub_in(h, ag_span, f'title="{o["intro_btn"]}"', f'title="{AGENCY_BTN}"')
        for i, (t, body) in enumerate(o.get("texts", [])):
            if i < len(AGENCY_TEXTS):
                h, _ = sub_text_full(h, t, AGENCY_TEXTS[i][0], ag_span)
                if body:
                    h, _ = sub_text_full(h, body, AGENCY_TEXTS[i][1], ag_span)
        h, _ = sub_re_in(h, ag_span, r'href="/agence-web-lyon/"', 'href="/about/"')
        note("agency 简介/按钮/理念已同步")

    # ---- locales 界面文案（HTML 侧）
    n_loc = 0
    for old, new in LOCALES_OLD.items():
        h, c = sub_any(h, old, new)
        n_loc += c
    note(f"HTML locales 文案替换 {n_loc} 处")

    # ---- 删奖项区块
    for marker in ("HomeAwardsHero", "HomeAwardsNumbers", "HomeAwardsList"):
        h, ok = remove_block(h, f'class="{marker}')
        note(f"删除 {marker}: {'成功' if ok else '未找到'}")

    # ---- agency / contact / footer
    # 用完整字符串精确替换：payload 里 agency.title 只是「Agence」，
    # 按它替换会把「Agence web Lyon」改成「关于我 web Lyon」
    for old_s, new_s in (
        ("Agence web lyon : création de site internet et design graphique", SEO_TITLE),
        ("Agence web lyon : Création de site internet sur-mesure et personnalisé.", SEO_TITLE),
        ("Agence web Lyon", AGENCY_TITLE),
        ('alt="Agence web Akaru"', 'alt="关于我"'),
    ):
        h, c = sub_text(h, old_s, new_s)
        if c:
            note(f"精确替换「{old_s[:28]}」{c} 处")
    h, _ = sub_text(h, str(orig["agency"]["startDate"]), AGENCY_YEAR)
    h, _ = sub_text_full(h, orig["contact"]["text"], CONTACT_TEXT)
    h, _ = sub_text(h, orig["contact"]["btn"], CONTACT_BTN)
    h, _ = sub_text(h, orig["desc"]["btn"], DESC_BTN_TITLE)
    if orig.get("copyright"):
        h, _ = sub_text(h, orig["copyright"], COPYRIGHT)
    h, _ = sub_text(h, " Akaru© 2026", " " + COPYRIGHT)
    for t in orig.get("footer_links", []):
        h, _ = sub_text(h, t, "")
    for t in orig.get("mails", []):
        h, _ = sub_text(h, t, "")
    for t in orig.get("phones", []):
        h, _ = sub_text(h, t, "")
    h, _ = sub_text(h, "Akaru", BRAND)
    note("agency/contact/footer 文案已改")

    # ---- 图片 + lqip
    h = map_images(h, img_map, {})
    h = fill_lqip(h, "narvyn-cover", 1920, 1080)
    note("图片引用已映射到自有 WebP")

    # ---- 联系地址块：<a> 里 4 个 <p>（含 Google Maps 链接）换成 2 行
    def _addr(m):
        head = re.sub(r'href="[^"]*"', f'href="{GITHUB}"', m.group(1))
        body = ('<!--[--><!--[--><p><!--[-->%s<!--]--></p>'
                '<p><!--[-->%s<!--]--></p><!--]--><!--]-->' % (ADDRESS[0], ADDRESS[1]))
        return head + body + m.group(3)
    h, na = re.subn(r'(<a\b[^>]*href="https://www\.google\.com/maps[^"]*"[^>]*>)(.*?)(</a>)',
                    _addr, h, flags=re.S)
    note(f"联系地址块替换 {na} 处")

    # ---- 导航悬停视频封面：原站是 Mux 缩略图，换成自有图
    h, nvp = re.subn(r'(<figure class="VideoLoop TheNavigation-video"[^>]*>.*?<img src=")[^"]*(")',
                     lambda m: m.group(1) + NAV_POSTER + m.group(2), h, flags=re.S)
    note(f"导航视频封面替换 {nvp} 处")

    # ---- 单独出现的「Agence」标题（agency 区块 h2）
    h, nb = re.subn(r'>Agence<', '>关于我<', h)
    note(f"独立 Agence 标题替换 {nb} 处")

    # ---- chunk 里硬编码的界面文案（SSR 文本要跟着 chunk 补丁同步）
    h, n_ui = re.subn(r">Menu<", ">菜单<", h)
    h, n_ui2 = re.subn(r">soon<", ">查看<", h)
    h, n_ui3 = re.subn(r">/ 2024<", ">/ 2026<", h)
    note(f"界面文案（Menu/soon/年份）替换 {n_ui + n_ui2 + n_ui3} 处")

    # ---- 奖项区块已删：去掉奖项 GLB 预取与 AwardList 样式（原站奖项商标）
    h, n_aw = re.subn(r'<link rel="prefetch" href="/_nuxt/(?:logo_awwwards|logo-fwa)[^"]*">', '', h)
    h, n_aw2 = re.subn(r'<link[^>]*href="/_nuxt/AwardList[^"]*"[^>]*>', '', h)
    note(f"去掉奖项 GLB 预取 {n_aw} 处、AwardList 样式 {n_aw2} 处")

    # ---- 残留的旧站内链：全部项目按钮 / 联系按钮 / 法律页空链接
    h, n1 = re.subn(r'href="/projets/"', 'href="/about/"', h)
    h, n2 = re.subn(r'href="/contact/"', 'href="/about/"', h)
    h, n3 = re.subn(r'<!--\[--><a href="/mentions-legales/"[^>]*>.*?</a><!--\]-->',
                    '<!--[--><!--]-->', h, flags=re.S)
    note(f"旧站内链改写：全部项目 {n1}，联系 {n2}，删法律空链接 {n3}")

    # ---- 清理残留法语 alt
    h, na = re.subn(r'alt="[^"]*(?:agence|Akaru|akaru|site vitrine|projet|lyon)[^"]*"',
                    'alt=""', h, flags=re.I)
    note(f"清理法语 alt {na} 处")

    # ---- 水合一致性：客户端渲染的节点 SSR 必须也有，否则 Vue 水合会错位
    # 实测：少了奖项 v-if 的注释节点，HomeExpertises 会被吞掉、HomeFooter 多出一个。
    h, n_cm = re.subn(
        r'(<div class="HomeSticky-step3"[^>]*>)</div>(</div></div></div>)(<div class="HomeExpertises)',
        lambda m: m.group(1) + "<!----></div>" + m.group(2) + "<!---->" + m.group(3),
        h, count=1)
    # 首页社交：payload 只留 1 个，SSR 也要只剩 1 个 <li>
    starts = [m.start() for m in re.finditer(r'<li class="HomeHero-social"', h)]
    for s in reversed(starts[1:]):
        e = h.find("</li>", s)
        if e > 0:
            h = h[:s] + h[e + 5:]
    # 联系区：邮箱 / 电话 payload 已清空，SSR 的空链接要一起删
    h, n_ml = re.subn(r'<a class="AppLink InfosContact-phone[^"]*" href="mailto:"[^>]*>.*?</a>',
                      '', h, flags=re.S)
    h, n_ph = re.subn(r'<a class="AppLink InfosContact-phone[^"]*" href="tel:[^"]*"[^>]*>.*?</a>',
                      '', h, flags=re.S)
    # 联系区社交：每列只留 1 个 <a>
    n_so = 0
    for m in list(re.finditer(r'<div class="InfosContact-col --socials[^"]*"[^>]*>', h))[::-1]:
        s = m.end()
        e = h.find("</div>", s)
        blk = h[s:e]
        st = [x.start() for x in re.finditer(r'<a class="AppLink InfosContact-social', blk)]
        for x in reversed(st[1:]):
            ee = blk.find("</a>", x)
            blk = blk[:x] + blk[ee + 4:]
            n_so += 1
        h = h[:s] + blk + h[e:]
    note(f"水合一致性：奖项注释 {n_cm}，首页社交删 {len(starts) - 1}，邮箱 {n_ml}，"
         f"电话 {n_ph}，联系社交删 {n_so}")

    # ---- 回填内联 __NUXT_DATA__（app state：导航 / 社交 / 联系 / locales / seo）
    new_raw, nd = fix_nuxt_data_raw(nuxt_raw, img_map)
    try:
        ndata = json.loads(new_raw)
        no = blank_orphans(ndata)
        new_raw = json.dumps(ndata, ensure_ascii=False, separators=(",", ":"))
        note(f"__NUXT_DATA__ 孤立节点清空 {no} 个")
    except Exception as e:
        note(f"__NUXT_DATA__ 孤立清理跳过: {e}")
    h = h.replace(NUXT_HOLE, nuxt_open + new_raw + nuxt_close)
    note(f"__NUXT_DATA__ 同步改写 {nd} 处")

    open(os.path.join(DST, "index.html"), "w", encoding="utf-8").write(h)


# ============================================================ main
if __name__ == "__main__":
    print("== payload ==")
    img_map, orig = build_payload()
    print(f"  图片映射 {len(img_map)} 条")
    print("== HTML ==")
    build_html(img_map, orig)
    print("== 完成 ==")
