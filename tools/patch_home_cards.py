# -*- coding: utf-8 -*-
"""把首页「项目列表」6 张卡片的图换成 1920x1080 的新卡片图，并修掉法语 alt。

背景（见 改动清单.md）：
- 卡片图框 = 1280/720（1.78），旧图 1200x573（2.09）放进去会被裁掉约一半宽度，
  只剩素材自带的深色底 -> 用户看到的「大黑边框」。
- 新图 narvyncard*/shicecard* 是 1920x1080，与图框同比例，不再裁切。

要同时改三处（否则 hydration 会把改过的内容覆盖回去 / 报 mismatch）：
  1) _payload.json 里的 image 对象（url / dimensions / lqip / modifiers）
  2) index.html 里 <img> 的 URL
  3) index.html 里 <img> 的 alt（SSR 里还是原站法语，payload 里已中文化）

modifiers（crop/hotspot）也要清：新卡片图没有原站 CMS 的构图信息，
留着会让客户端按新尺寸算 rect 参数，和 SSR 里的对不上 -> hydration mismatch。

注意：HTML 是按偏移量替换的，必须**从后往前**改，
否则前面一次替换改变了字符串长度，后面的偏移就错位了（会把后一张的标签插进来）。

幂等：每一步单独判断，已经改过的跳过。
"""
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import buildlib  # noqa: E402

# (旧 ref, 新 id, 中文 alt, HTML 里可能出现的旧文件名)
SIMPLE = [
    ("image-narvynfeat1-1200x573-webp", "narvyncard1", "Narvyn 首页",
     ["narvynfeat1-1200x573"]),
    ("image-narvynfeat2-1200x573-webp", "narvyncard2", "Narvyn 下载中心",
     ["narvynfeat2-1200x573"]),
    ("image-narvynfeat3-1200x573-webp", "narvyncard3", "Narvyn 模拟器",
     ["narvynfeat3-1200x573"]),
    ("image-shicefeat1-1200x573-webp", "shicecard1", "拾册 筛选",
     ["shicefeat1-1200x573"]),
    ("image-shicefeat2-1200x573-webp", "shicecard2", "拾册 详情",
     ["shicefeat2-1200x573"]),
    # 第 6 张：交付版 HTML 里写的是 shice-cover（原站同一张图被两个槽位共用，
    # builder 的 HTML 走 hash 映射、payload 走 spec，导致两边不一致），
    # hydration 之后才换成 shicefeat3 —— 所以两个旧文件名都要替换。
    ("image-shicefeat3-1200x573-webp", "shicecard3", "拾册 下载",
     ["shicefeat3-1200x573", "shice-cover-1920x1080"]),
]
NW, NH = 1920, 1080
ASPECT = NW / NH


def resolve(d, ref):
    if not isinstance(ref, int):
        return ref
    v = d[ref]
    if isinstance(v, list) and v and isinstance(v[0], str) and v[0] in buildlib.SPECIAL:
        return resolve(d, v[1]) if len(v) > 1 else None
    return v


def append_node(d, value):
    d.append(value)
    return len(d) - 1


def patch_payload():
    path = os.path.join(ROOT, "_payload.json")
    d = json.load(io.open(path, encoding="utf-8"))
    changed = 0
    for old_ref, new_id, alt, _files in SIMPLE:
        new_ref = f"image-{new_id}-{NW}x{NH}-webp"
        for node in d:
            if not isinstance(node, dict) or "url" not in node:
                continue
            if resolve(d, node["url"]) not in (old_ref, new_ref):
                continue
            if resolve(d, node.get("alt")) != alt:
                continue
            if resolve(d, node["url"]) != new_ref:
                dim = d[node["dimensions"]]
                node["url"] = append_node(d, new_ref)
                node["dimensions"] = append_node(d, {
                    "_type": dim["_type"],
                    "aspectRatio": append_node(d, ASPECT),
                    "height": append_node(d, NH),
                    "width": append_node(d, NW),
                })
                lq = buildlib.make_lqip(new_id, NW, NH)
                if lq:
                    node["lqip"] = append_node(d, lq)
                changed += 1
                print(f"  payload: {alt} -> {new_ref}")
            if resolve(d, node["modifiers"]):
                node["modifiers"] = append_node(d, {})
                changed += 1
                print(f"  payload: {alt} 清掉 crop/hotspot modifiers")
    if changed:
        io.open(path, "w", encoding="utf-8").write(
            json.dumps(d, ensure_ascii=False, separators=(",", ":")))
    print(f"  payload 共改 {changed} 处")


IMG_RE = re.compile(r'<img\b[^>]*>')
ALT_RE = re.compile(r'\salt="[^"]*"')
RECT_RE = re.compile(r"&(?:amp;)?(?:rect|fp-x|fp-y)=[^&\" ]*")


def imgs_in_class(html, cls):
    """class 里含 cls 的 AppImage 根 div 之后的第一个 <img>（按出现顺序）。"""
    marks = [m.start() for m in re.finditer(re.escape(cls) + r'"', html)]
    out = []
    for i, pos in enumerate(marks):
        end = marks[i + 1] if i + 1 < len(marks) else len(html)
        m = IMG_RE.search(html[pos:end])
        if m:
            out.append((pos + m.start(), pos + m.end(), m.group(0)))
    return out


def patch_html():
    path = os.path.join(ROOT, "index.html")
    html = io.open(path, encoding="utf-8").read()
    changed = 0

    # --- 项目列表 6 张卡片：从后往前改，避免偏移错位
    simple_imgs = imgs_in_class(html, "AppImage HomeProjectItem-image")
    if len(simple_imgs) != len(SIMPLE):
        raise SystemExit(f"项目卡片 img 数不符: {len(simple_imgs)}")
    for (_oref, new_id, alt, old_files), (s0, e0, tag) in reversed(
            list(zip(SIMPLE, simple_imgs))):
        new_file = f"{new_id}-{NW}x{NH}.webp"
        new_tag = tag
        for old_file in old_files:
            if old_file + ".webp" in new_tag:
                new_tag = new_tag.replace(old_file + ".webp", new_file)
                changed += 1
                print(f"  html: {old_file} -> {new_file}")
        stripped = RECT_RE.sub("", new_tag)
        if stripped != new_tag:
            new_tag = stripped
            changed += 1
            print(f"  html: {new_file} 去掉 rect/fp 参数")
        with_alt = ALT_RE.sub(f' alt="{alt}"', new_tag)
        if with_alt != new_tag:
            new_tag = with_alt
            changed += 1
            print(f"  html: alt -> {alt}")
        html = html[:s0] + new_tag + html[e0:]

    # --- 精选项目 2 张：alt 换成 payload 里的中文（从后往前改）
    d = json.load(io.open(os.path.join(ROOT, "_payload.json"), encoding="utf-8"))
    alts = {}
    for node in d:
        if isinstance(node, dict) and "url" in node and "alt" in node:
            u = resolve(d, node["url"])
            a = resolve(d, node["alt"])
            if isinstance(u, str) and isinstance(a, str) and u.startswith("image-"):
                if not alts.get(u) or len(a) > len(alts[u]):
                    alts[u] = a
    for (s0, e0, tag) in reversed(imgs_in_class(html, "AppImage HomeFeaturedProjectItem-image")):
        m = re.search(r'src="([^"]+)"', tag)
        if not m:
            continue
        url = m.group(1)
        key = [k for k in alts if k.split("-")[1] in url]
        if not key:
            continue
        want = alts[key[0]]
        if not want:
            continue
        with_alt = ALT_RE.sub(f' alt="{want}"', tag)
        if with_alt != tag:
            html = html[:s0] + with_alt + html[e0:]
            changed += 1
            print(f"  html: featured alt -> {want}")

    io.open(path, "w", encoding="utf-8").write(html)
    print(f"  html 共改 {changed} 处")


print("== 修首页卡片图 ==")
patch_payload()
patch_html()
print("== 完成 ==")
