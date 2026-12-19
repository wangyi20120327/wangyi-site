# -*- coding: utf-8 -*-
"""构建工具：payload(devalue) 与 HTML 的同步改写。

核心约束（见 findings.md §2）：HTML 的 SSR DOM 与 payload 数据必须一致，
否则 hydration 会把改过的内容覆盖回去。所以两边用同一份内容定义。
"""
import json
import os
import re
import base64
import io
from PIL import Image

SRC = r"C:\Users\111\Desktop\ruanjian\akaru-mirror\site"
DST = r"C:\Users\111\Desktop\ruanjian\wangyi-site"
IMG_DIR = os.path.join(DST, "cdn.sanity.io", "images", "zvxprgaj", "production")

SPECIAL = {"Reactive", "ShallowReactive", "Ref", "ShallowRef",
           "EmptyRef", "EmptyShallowRef", "NuxtError", "Empty"}


# ---------------------------------------------------------------- payload
class Payload:
    """devalue 扁平数组的路径访问器。字符串是叶子节点，可直接覆盖。"""

    def __init__(self, data):
        self.d = data

    @staticmethod
    def _unwrap(d, ref):
        """处理 ['ShallowReactive', n] 这类特殊标记"""
        v = d[ref]
        if isinstance(v, list) and v and isinstance(v[0], str) and v[0] in SPECIAL:
            return v[1]
        return ref

    def node(self, path):
        """沿路径返回 (末端索引或None, 末端值)

        顶层 d[0] 形如 {"data": n, "prerenderedAt": ...}，这里自动进入 data，
        所以调用方直接写 ["get-home-fr", ...] 即可。
        """
        cur = self.d[0]
        idx = None
        if isinstance(cur, dict) and "data" in cur:
            ref = cur["data"]
            if isinstance(ref, int):
                idx = self._unwrap(self.d, ref)
                cur = self.d[idx]
            else:
                cur = ref
        for k in path:
            if isinstance(cur, dict):
                ref = cur[k]
            elif isinstance(cur, list):
                ref = cur[int(k)]
            else:
                raise TypeError(f"路径 {path} 在 {k} 处遇到非容器 {type(cur)}")
            if isinstance(ref, int):
                idx = self._unwrap(self.d, ref)
                cur = self.d[idx]
            else:
                idx = None
                cur = ref
        return idx, cur

    def set(self, path, value):
        """覆盖路径末端的叶子值"""
        _, parent = self.node(path[:-1])
        key = path[-1]
        if isinstance(parent, dict):
            ref = parent[key]
        elif isinstance(parent, list):
            key = int(key)
            ref = parent[key]
        else:
            raise TypeError(f"父节点不是容器: {path}")
        parent[key] = to_node(self.d, value)

    def truncate(self, path, n):
        """把数组截断到前 n 个元素"""
        idx, cur = self.node(path)
        if isinstance(cur, list) and len(cur) > n:
            del cur[n:]
        return len(cur) if isinstance(cur, list) else 0

    def items(self, path):
        _, cur = self.node(path)
        return cur if isinstance(cur, list) else []

    def dump(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.d, f, ensure_ascii=False, separators=(",", ":"))


def to_node(data, v):
    """把任意 Python 值转成 devalue 节点，返回其索引。

    devalue 的对象/数组成员必须是索引（int），直接塞字符串/字典会被
    解析器当成引用而读错。所有写入都必须走这里。
    """
    if isinstance(v, dict):
        node = {k: to_node(data, x) for k, x in v.items()}
    elif isinstance(v, list):
        node = [to_node(data, x) for x in v]
    else:
        node = v
    data.append(node)
    return len(data) - 1


def unshare(data):
    """devalue 会对相同字符串去重，多个字段可能共享同一节点。

    直接覆盖共享节点会污染其他字段（例如 header.links[0].title 与
    projectsDesc.title 都是 "Projets"，改一个另一个跟着变）。
    这里先把被多次引用的字符串节点拆成每个引用一份独立副本。

    返回新建的节点数。
    """
    from collections import Counter
    refs = Counter()
    for node in data:
        if isinstance(node, dict):
            for v in node.values():
                if isinstance(v, int):
                    refs[v] += 1
        elif isinstance(node, list):
            for v in node:
                if isinstance(v, int):
                    refs[v] += 1
    shared = {i for i, c in refs.items()
              if c > 1 and i < len(data) and isinstance(data[i], str)}
    if not shared:
        return 0
    made = 0
    for node in data:
        if isinstance(node, dict):
            for k, v in list(node.items()):
                if isinstance(v, int) and v in shared:
                    data.append(data[v])
                    node[k] = len(data) - 1
                    made += 1
        elif isinstance(node, list):
            for i, v in enumerate(node):
                if isinstance(v, int) and v in shared:
                    data.append(data[v])
                    node[i] = len(data) - 1
                    made += 1
    return made


def load_payload(p):
    with open(p, encoding="utf-8") as f:
        return Payload(json.load(f))


# ---------------------------------------------------------------- 图片
IMG_RE = re.compile(
    r"/cdn\.sanity\.io/images/zvxprgaj/production/([a-f0-9]{20,})-(\d+)x(\d+)\.(jpg|png|webp)")
REF_RE = re.compile(r"image-([a-f0-9]{20,})-(\d+)x(\d+)-(jpg|png|webp)")
LQIP_RE = re.compile(r"data:image/jpeg;base64,[A-Za-z0-9+/=]{80,}")


def make_lqip(img_id, w, h, box=24):
    """生成模糊占位图（base64 JPEG）"""
    p = os.path.join(IMG_DIR, f"{img_id}-{w}x{h}.webp")
    if not os.path.exists(p):
        return ""
    im = Image.open(p).convert("RGB")
    im.thumbnail((box, box), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=40)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


FALLBACK = ("narvyn-cover", 1920, 1080)


def map_images(text, img_map, lqip_cache, fallback=FALLBACK):
    """把原站图片引用映射到自有素材。img_map: {原hash: (新id, 宽, 高)}

    未记录的 hash（例如 HTML 与 payload 版本不一致的图）用 fallback 兜底，
    避免首屏出现 404 或露出原站素材。
    """
    def repl_url(m):
        nid, nw, nh = img_map.get(m.group(1), fallback)
        return f"/cdn.sanity.io/images/zvxprgaj/production/{nid}-{nw}x{nh}.webp"

    def repl_ref(m):
        nid, nw, nh = img_map.get(m.group(1), fallback)
        return f"image-{nid}-{nw}x{nh}-webp"

    text = IMG_RE.sub(repl_url, text)
    text = REF_RE.sub(repl_ref, text)
    return text


def fill_lqip(text, default_id, w, h):
    """把原站 lqip 换成默认占位图"""
    lq = make_lqip(default_id, w, h)
    if not lq:
        return text
    return LQIP_RE.sub(lq, text)


# ---------------------------------------------------------------- HTML
DIV_RE = re.compile(r"<div\b|</div>")


def block_end(html, start):
    """从 <div 起始处做标签平衡，返回该块结束位置（含 </div>）"""
    depth = 0
    i = start
    while True:
        m = DIV_RE.search(html, i)
        if not m:
            return -1
        if m.group(0) == "</div>":
            depth -= 1
            if depth == 0:
                return m.end()
        else:
            depth += 1
        i = m.end()


def remove_block(html, marker):
    """删除包含 marker 的整个 <div> 块"""
    i = html.find(marker)
    if i < 0:
        return html, False
    s = html.rfind("<div", 0, i)
    if s < 0:
        return html, False
    e = block_end(html, s)
    if e < 0:
        return html, False
    return html[:s] + html[e:], True


def keep_n_items(html, cls_pat, n):
    """保留前 n 个匹配 class 的 <div> 块，删除其余"""
    pat = re.compile(r'<div class="[^"]*' + cls_pat + r'[^"]*"')
    starts = [m.start() for m in pat.finditer(html)]
    removed = 0
    for s in reversed(starts[n:]):
        e = block_end(html, s)
        if e > 0:
            html = html[:s] + html[e:]
            removed += 1
    return html, removed


def nth_item(html, cls_exact, n):
    """返回第 n 个匹配块的 (start, end)。class 必须以 cls_exact 开头，
    否则会误匹配到 -inner / -content 之类子元素。"""
    pat = re.compile(r'<div class="' + re.escape(cls_exact) + r'(?: [^"]*)?"')
    starts = [m.start() for m in pat.finditer(html)]
    if n >= len(starts):
        return None
    s = starts[n]
    return s, block_end(html, s)


def sub_in(html, span, old, new, count=1):
    """在 (start, end) 区间内替换文本"""
    if not span:
        return html, 0
    s, e = span
    seg = html[s:e]
    n = seg.count(old)
    if n == 0:
        return html, 0
    seg2 = seg.replace(old, new, count)
    return html[:s] + seg2 + html[e:], n


def esc(s):
    """HTML 文本转义（用于匹配 SSR 输出里的实体）"""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def sub_text(html, old, new, span=None):
    """替换文本，同时尝试原样与转义两种形式"""
    total = 0
    for o, n in ((old, new), (esc(old), esc(new))):
        if span:
            html, c = sub_in(html, span, o, n)
        else:
            c = html.count(o)
            if c:
                html = html.replace(o, n)
        total += c
    return html, total


# ---------------------------------------------------------------- 孤立节点
_SPECIAL = {"Reactive", "ShallowReactive", "Ref", "ShallowRef", "EmptyRef",
            "EmptyShallowRef", "NuxtError", "Empty", "Set", "Map"}


def blank_orphans(d):
    """把没被任何节点引用的节点清空（被删区块留下的原站数据）。

    从 d[0] 出发遍历所有 int 引用，收集可达节点；其余节点（字符串 / 对象 / 数组）
    一律置空。devalue 数组允许混合类型，清空后 parse 仍然正常。
    """
    seen = set()
    stack = [0]
    while stack:
        i = stack.pop()
        if not isinstance(i, int) or i < 0 or i >= len(d) or i in seen:
            continue
        seen.add(i)
        node = d[i]
        if isinstance(node, dict):
            for v in node.values():
                if isinstance(v, int):
                    stack.append(v)
        elif isinstance(node, list):
            if node and isinstance(node[0], str) and node[0] in _SPECIAL:
                if len(node) > 1 and isinstance(node[1], int):
                    stack.append(node[1])
                continue
            for v in node:
                if isinstance(v, int):
                    stack.append(v)
    n = 0
    for i, node in enumerate(d):
        if i not in seen and node not in ("", None, 0):
            d[i] = ""
            n += 1
    return n
