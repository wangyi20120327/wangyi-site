# -*- coding: utf-8 -*-
"""生成聚合站给两个 App 用的更新清单与公告文件（narvyn/ 与 shice/ 下各两个 JSON）。

为什么需要这个脚本
------------------
原 Narvyn 官网（narvyn.pages.dev）与拾册官网（pageants.pages.dev）已合并到聚合站
（wangyi-site，Cloudflare Pages 从仓库根部署，输出目录 /）。App 端的「检查更新」
与「拉公告」要改成从聚合站取数，取数地址**按 App 分目录**：

    narvyn/update.json          Narvyn 的更新清单
    narvyn/announcements.json   Narvyn 的公告清单
    shice/update.json           拾册（ShiCe）的更新清单
    shice/announcements.json    拾册（ShiCe）的公告清单

这四个文件**不是手写的**：本脚本拉底稿 → 改下载地址 / 图片直链 → 按排除清单剔除指定公告 → 落盘，
以后发版时改脚本顶部的版本常量再跑一次即可（幂等，可重复执行）。

来源（底稿）
------------
默认来源 = **仓内底稿目录 tools/release-source/**（随仓入库，说明见该目录的 README.md）：
    narvyn-update.json / narvyn-announcements.json
    shice-update.json / shice-announcements.json

★ 2026-12-23 起改用仓内底稿的原因：老站 narvyn.pages.dev 还在线，但停在 **1.5.1 / versionCode 7**；
  聚合站要托管的 Narvyn 已经是 **1.6.1 / versionCode 9**，老站拿不到这份清单。
  底稿随仓入库 ⇒ 脚本默认离线可跑、--check 不依赖外网，老站下线也不影响重跑。

联网拉老站底稿（老站发新公告时用）：
    Narvyn 更新清单   https://narvyn.pages.dev/update.json
    Narvyn 公告清单   https://narvyn.pages.dev/announcements.json
    拾册更新清单      https://pageants.pages.dev/update.json
    拾册公告清单      https://pageants.pages.dev/announcements.json

    python tools/build_release_json.py --online        # 忽略仓内底稿，直接联网拉

指定别的底稿目录（临时替换用）：
    python tools/build_release_json.py --source-dir <该目录>

改写规则（只改这些，别的照抄底稿）
----------------------------------
1. 下载地址一律指向聚合站，**主源在前、备用源在后**：
       主源   https://eir.loc.cc/downloads/<APK>
       备源   https://wangyi-site.pages.dev/downloads/<APK>
2. Narvyn 清单：url = 主源，urlBackup = 备源（该字段底稿就有，不新增）。
3. 拾册清单：apkUrl = 主源。拾册清单**结构里没有备用地址字段**
   （App 端只认 versionCode/versionName/apkUrl/updateLog/force，多写的键不会被读），
   所以拾册的备用源只能放在 App 端的候选源清单里
   （app/.../update/UpdateConfig.kt 的 DEFAULT_MANIFEST_URLS），不写进这个 JSON。
4. 版本号**照抄底稿**，脚本不擅自递增：底稿与脚本顶部的版本常量不一致时直接报错，
   发版时先改常量再跑。
   （2026-12-23 起底稿 = 仓内 tools/release-source/，其中 narvyn-update.json 已是 1.6.1 / v9
   的发布清单。--online 模式下老站若还停在旧版，会按这条规则报错，不会写出版本不符的清单。）
5. 公告条目**除「排除清单」外一条不删不改**，只做「指向老站的下载链接 / 图片直链 → 聚合站」的改写。
   - 下载链接：底稿的公告正文里没有指向老站的下载链接（清单里的 APK 链接见规则 1/2/3）。
   - 图片直链：底稿的 images 指向 narvyn.pages.dev/assets/img/*.webp。这三张图
     （shot-home / shot-downloads / shot-emulator）已于 2026-12-23 从老站原样下载
     （HTTP 200、同名同字节）迁入本仓 assets/img/narvyn/，脚本一律把图片直链改写成
     https://eir.loc.cc/assets/img/narvyn/<文件名>，老站下线后公告图墙不再腐烂。
     ※ 以后新增图片：先把图放进 assets/img/narvyn/（保持同名同字节），
       再把下面 OLD_IMG_PATTERN 的后缀范围扩到对应格式；
       扩展前脚本会把新格式的直链留在老站（老站还在时暂时看不出问题，下线即烂）。
6. 不发明字段、不删字段：底稿有的键一律保留
   （含 Narvyn 公告的 _comment / _note2；_comment 由本脚本固定成新托管点的说明，
   公告条目内容一律以底稿为准）。
   ★ 唯一的例外 = 拾册清单的 sha1 / apkSize：这两个字段**按 downloads/ 里的实际
   APK 现算**（2026-12-23 加），不从底稿照抄 —— 换包后底稿里的老值必然对不上。
   App 端 UpdateManifestParser 全用 opt* 容错，多出来的 sha1 会被静默忽略。

公告排除清单（EXCLUDED_ANNOUNCEMENT_IDS）
-----------------------------------------
按 id 命中并剔除，只影响 Narvyn 公告，其余条目原样保留：
    p-2026-10-07-clock  《听 100 万遍〈反方向的钟〉能回到国庆前吗？》
★ 用户 2026-12-23 拍板删除：这条是**实测性质的弹窗公告** ——
  正文自称「实验记录」、个人向视频、kind=popup 每次冷启动都弹、
  视频挂在 gh.zwy.one 反代上实测不可用（点开大概率白屏）。
  排除规则写死在脚本里 ⇒ 下次重跑脚本不会把它生成回来，
  产物与仓库现状保持一致（--check 可验证）。

字段口径（与两个 App 的解析代码一致）
--------------------------------------
- Narvyn 更新清单：narvyn/lib/update_service.dart 的 UpdateManifest.tryParse
  读 versionName / versionCode / title / forceUpdate / url / urlBackup / apkSize / notes
  （底稿里的 sha1 当前 App 不读，但保留，且由本脚本按实际 APK 校验）。
- Narvyn 公告：narvyn/lib/announcements.dart 的 Announcement.fromJson
  读 id / title / kind / summary / body / images / videos / date / expiresAt，
  外层结构是 {"items": [...]}。
- 拾册更新清单：update/UpdateManifestParser.kt 读
  versionCode / versionName / apkUrl / updateLog / force（另认 apkSize / publishedAt）。
  ★ 清单里的 sha1 是本脚本按实际 APK 算出来、给人和工具核对的（**大写十六进制**）；
  App 不读（opt* 会忽略）。
- 拾册公告：update/Announcement.kt 的 AnnouncementParser 读 JSON 数组，
  每条 id / kind / title / summary / body / date（另认 expiresAt）。

用法
----
    python tools/build_release_json.py                # 用仓内底稿 tools/release-source/ 生成
    python tools/build_release_json.py --check        # 只校验现网文件是否一致，不写盘
    python tools/build_release_json.py --online       # 改从老站实时拉底稿
    python tools/build_release_json.py --source-dir D # 指定别的底稿目录
"""
import argparse
import hashlib
import io
import json
import os
import re
import sys
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOWNLOADS = os.path.join(ROOT, "downloads")

# --- 底稿来源：默认仓内 tools/release-source/（随仓入库，离线可复现；见该目录 README.md）---
RELEASE_SOURCE_DIR = os.path.join(ROOT, "tools", "release-source")

# --- 版本与产物常量：发版时改这里，然后重跑本脚本 ---
NARVYN_VERSION_NAME = "1.6.1"
NARVYN_VERSION_CODE = 9
NARVYN_APK = "narvyn-v1.6.1.apk"

SHICE_VERSION_NAME = "3.5"
SHICE_VERSION_CODE = 14
SHICE_APK = "shice-v3.5.apk"

# --- 地址：主源在前、备用源在后 ---
MAIN_BASE = "https://eir.loc.cc"
BACKUP_BASE = "https://wangyi-site.pages.dev"

NARVYN_MAIN_URL = MAIN_BASE + "/downloads/" + NARVYN_APK
NARVYN_BACKUP_URL = BACKUP_BASE + "/downloads/" + NARVYN_APK
SHICE_MAIN_URL = MAIN_BASE + "/downloads/" + SHICE_APK
SHICE_BACKUP_URL = BACKUP_BASE + "/downloads/" + SHICE_APK

# --- 来源（底稿）→ 目标路径 ---
SOURCES = {
    "narvyn-update.json": "https://narvyn.pages.dev/update.json",
    "narvyn-announcements.json": "https://narvyn.pages.dev/announcements.json",
    "shice-update.json": "https://pageants.pages.dev/update.json",
    "shice-announcements.json": "https://pageants.pages.dev/announcements.json",
}
TARGETS = {
    "narvyn-update.json": os.path.join("narvyn", "update.json"),
    "narvyn-announcements.json": os.path.join("narvyn", "announcements.json"),
    "shice-update.json": os.path.join("shice", "update.json"),
    "shice-announcements.json": os.path.join("shice", "announcements.json"),
}

# 公告/日志里凡是指向老站 APK 的链接，一律改到聚合站主源。
OLD_APK_PATTERNS = [
    (re.compile(r"https?://narvyn\.pages\.dev/(?:download/)?Narvyn\.apk", re.I), NARVYN_MAIN_URL),
    (re.compile(r"https?://pageants\.pages\.dev/downloads/ShiCe-v[\d.]+\.apk", re.I), SHICE_MAIN_URL),
]

# 公告图墙直链：老站 narvyn.pages.dev/assets/img/<文件名> → 聚合站 /assets/img/narvyn/<文件名>。
# 这三张图已随仓入库（同名同字节，见规则 5），老站下线后直链不烂。
# 只覆盖 .webp：新增其它格式的图片要先迁进 assets/img/narvyn/，再把这里的正则后缀扩开。
NARVYN_IMG_DIR = "assets/img/narvyn"
OLD_IMG_PATTERN = re.compile(
    r"https?://narvyn\.pages\.dev/assets/img/([A-Za-z0-9._-]+\.webp)", re.I)

# ★ 公告排除清单（按 id 命中，只影响 Narvyn 公告，其余条目原样保留）。
#   用户 2026-12-23 决定删除「实测性质的弹窗公告」：
#     p-2026-10-07-clock 《听 100 万遍〈反方向的钟〉能回到国庆前吗？》
#   判据：正文自称「实验记录」、个人向视频、kind=popup 每次冷启动都弹、
#         视频挂在 gh.zwy.one 反代上实测不可用（点开大概率白屏）。
#   2026-12-24 追加排除：
#     p-2026-10-22-rollback 《版本回退说明：网络版已退回 1.5.1》
#   判据：聚合站上线 1.6.1 后这条公告仍写「官网下载与应用内更新都指向 1.5.1」，
#         与线上现状自相矛盾（HANDOFF 开放项 5）。
#   规则写死在这里 ⇒ 重跑脚本不会把它生成回来，产物与仓库现状保持一致。
EXCLUDED_ANNOUNCEMENT_IDS = (
    "p-2026-10-07-clock",
    "p-2026-10-22-rollback",
)

# Narvyn 公告文件顶部的说明（随托管点变化，由脚本固定）。
NARVYN_ANNOUNCEMENT_COMMENT = (
    "Narvyn 公告清单。与 update.json 同一托管点、同一套发布流程："
    "★ 2026-12-23 起原 narvyn.pages.dev 官网与 pageants.pages.dev 官网合并到聚合站，"
    "改完提交到 wangyi-site 仓（Cloudflare Pages 从仓库根部署，输出目录 /），"
    "公告落在 narvyn/announcements.json。"
    "App 端读取地址 = narvyn/lib/release_sources.dart 的 ReleaseSources.announcementEndpoints"
    "（主源在前、备用源在后）；解析代码 = narvyn/lib/announcements.dart。"
    "字段含义：kind = 'resident' 常驻（首页顶部圆角卡，多条自动轮播）| 'popup' 即时"
    "（冷启动弹窗，右下角可关，只弹 date 最新的那一条）；summary 是卡片上的一行摘要；"
    "body 是详情页正文（Markdown）；images / videos 是详情页的图墙与播放卡，"
    "必须给 https 直链，非 http 开头的条目会被丢掉。"
)


def load_sources(source_dir):
    """拉（或读）四份底稿并解析成 JSON。"""
    data = {}
    for name, url in SOURCES.items():
        if source_dir:
            path = os.path.join(source_dir, name)
            if not os.path.exists(path):
                raise SystemExit("[错误] 离线来源缺文件：" + path)
            raw = io.open(path, "rb").read().decode("utf-8")
            origin = path
        else:
            req = urllib.request.Request(url, headers={"User-Agent": "wangyi-site-tools/1.0"})
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    raw = resp.read().decode("utf-8")
            except Exception as e:  # 源站不通时不要写出半成品
                raise SystemExit("[错误] 取不到底稿 " + url + "：" + repr(e)
                                 + "\n       老站下线后请改用 --source-dir 离线生成")
            origin = url
        try:
            data[name] = json.loads(raw)
        except json.JSONDecodeError as e:
            raise SystemExit("[错误] 底稿不是合法 JSON（" + origin + "）：" + str(e))
        print("  [底稿] " + name + "  <-  " + origin)
    return data


def rewrite_urls(obj):
    """递归替换字符串里指向老站的链接：老站 APK 直链、老站公告图片直链。"""
    if isinstance(obj, str):
        out = obj
        for pattern, replacement in OLD_APK_PATTERNS:
            out = pattern.sub(replacement, out)
        out = OLD_IMG_PATTERN.sub(
            lambda m: MAIN_BASE + "/" + NARVYN_IMG_DIR + "/" + m.group(1), out)
        return out
    if isinstance(obj, list):
        return [rewrite_urls(v) for v in obj]
    if isinstance(obj, dict):
        return {k: rewrite_urls(v) for k, v in obj.items()}
    return obj


def expect_version(label, manifest, name_key, code_key, want_name, want_code):
    """底稿版本必须与脚本顶部的常量一致，不一致就报错（防止擅自递增或漏改）。"""
    got_name = str(manifest.get(name_key, ""))
    got_code = manifest.get(code_key)
    if got_name != want_name or got_code != want_code:
        raise SystemExit(
            "[错误] " + label + " 底稿版本与脚本常量不一致：底稿 " + got_name + "(" + str(got_code) + ")"
            "，常量 " + want_name + "(" + str(want_code) + ")。"
            "\n       发版时先改脚本顶部常量，再重新生成。"
            "\n       底稿可能停在旧版：默认读仓内 tools/release-source/，"
            "\n       --online 读的是老站实时底稿（老站可能还没发这一版）。")
    print("  [版本] " + label + " " + got_name + " (versionCode " + str(got_code) + ")")


def apk_facts(apk_name):
    """实际 APK 的大小与 sha1；文件不在就返回 None。"""
    path = os.path.join(DOWNLOADS, apk_name)
    if not os.path.exists(path):
        print("  [跳过] 本地没有 downloads/" + apk_name + "，不校验大小与 sha1")
        return None
    h = hashlib.sha1()
    with io.open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    size = os.path.getsize(path)
    print("  [APK] " + apk_name + "  size=" + str(size) + "  sha1=" + h.hexdigest())
    return size, h.hexdigest()


def build_narvyn_update(src):
    m = dict(src)  # 底稿有的键一个都不删
    expect_version("Narvyn 清单", m, "versionName", "versionCode",
                   NARVYN_VERSION_NAME, NARVYN_VERSION_CODE)
    m["url"] = NARVYN_MAIN_URL
    m["urlBackup"] = NARVYN_BACKUP_URL
    m = rewrite_urls(m)
    facts = apk_facts(NARVYN_APK)
    if facts:
        size, sha1 = facts
        if m.get("apkSize") not in (None, size):
            raise SystemExit("[错误] apkSize 与实际 APK 不符：清单 " + str(m.get("apkSize"))
                             + "，实际 " + str(size))
        if m.get("sha1") and str(m["sha1"]).lower() != sha1:
            raise SystemExit("[错误] sha1 与实际 APK 不符：清单 " + str(m["sha1"]) + "，实际 " + sha1)
        print("  [校验] apkSize / sha1 与实际 APK 一致")
    return m


def build_narvyn_announcements(src):
    a = rewrite_urls(src)
    if not isinstance(a, dict) or not isinstance(a.get("items"), list):
        raise SystemExit("[错误] Narvyn 公告底稿结构不对（应为带 items 数组的 JSON 对象）")
    a["_comment"] = NARVYN_ANNOUNCEMENT_COMMENT  # 说明随托管点更新，条目不动
    # 按排除清单剔除条目（只认 id，逐条精确匹配），其余条目原样保留。
    total = len(a["items"])
    kept = []
    dropped = []
    for it in a["items"]:
        item_id = str(it.get("id", ""))
        if item_id in EXCLUDED_ANNOUNCEMENT_IDS:
            dropped.append(item_id)
            continue
        kept.append(it)
    a["items"] = kept
    if dropped:
        print("  [排除] 按排除清单剔除公告条目：" + "、".join(dropped))
    print("  [公告] 条目 " + str(len(kept)) + " 条（底稿 " + str(total)
          + " 条，剔除 " + str(len(dropped)) + " 条，其余原样保留）")
    return a


def build_shice_update(src):
    m = dict(src)
    expect_version("拾册清单", m, "versionName", "versionCode",
                   SHICE_VERSION_NAME, SHICE_VERSION_CODE)
    m["apkUrl"] = SHICE_MAIN_URL
    m = rewrite_urls(m)
    facts = apk_facts(SHICE_APK)
    if facts is None:
        raise SystemExit("[错误] 本地没有 downloads/" + SHICE_APK
                         + "，算不出拾册清单的 sha1/apkSize；先把包放进 downloads/ 再跑。")
    size, sha1 = facts
    # sha1 / apkSize 一律**按实际 APK 现算**，不从底稿照抄 ——
    # 底稿是发版前的老值，换包后必然对不上；这里算出来的才是权威。
    # （App 端 UpdateManifestParser 全用 opt* 容错，多出来的 sha1 键会被静默忽略，
    #  apkSize 它本来就读。）
    # sha1 统一用**大写**十六进制：与 Narvyn 清单同格式，方便人和工具逐字核对。
    m["sha1"] = sha1.upper()
    m["apkSize"] = size
    print("  [写入] 拾册清单 sha1=" + m["sha1"] + "  apkSize=" + str(size))
    return m


def build_shice_announcements(src):
    a = rewrite_urls(src)
    if not isinstance(a, list):
        raise SystemExit("[错误] 拾册公告底稿结构不对（应为 JSON 数组）")
    print("  [公告] 条目 " + str(len(a)) + " 条，一条不删不改（拾册无排除规则）")
    return a


BUILDERS = {
    "narvyn-update.json": build_narvyn_update,
    "narvyn-announcements.json": build_narvyn_announcements,
    "shice-update.json": build_shice_update,
    "shice-announcements.json": build_shice_announcements,
}


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def main():
    ap = argparse.ArgumentParser(description="生成聚合站的四个更新/公告 JSON")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--source-dir", help="指定底稿目录（不填则用仓内 tools/release-source/）")
    src.add_argument("--online", action="store_true", help="忽略仓内底稿，直接联网拉老站底稿")
    ap.add_argument("--check", action="store_true", help="只校验现网文件是否与生成结果一致，不写盘")
    ap.add_argument("--out-dir", help="输出根目录（默认仓库根）")
    args = ap.parse_args()

    out_root = os.path.abspath(args.out_dir) if args.out_dir else ROOT

    # 底稿来源：仓内 tools/release-source/（默认）> 指定目录 > 老站联网
    source_dir = args.source_dir
    print("== 底稿来源 ==")
    if source_dir:
        print("  指定目录 " + source_dir)
    elif args.online:
        print("  老站联网拉取（--online）")
    elif os.path.isdir(RELEASE_SOURCE_DIR):
        source_dir = RELEASE_SOURCE_DIR
        print("  仓内底稿 " + os.path.relpath(RELEASE_SOURCE_DIR, ROOT))
    else:
        print("  [警告] 仓内底稿目录不存在，改用老站联网拉取")

    print("== 拉底稿 ==")
    sources = load_sources(source_dir)

    print("== 生成 ==")
    results = {}
    for name in ("narvyn-update.json", "narvyn-announcements.json",
                 "shice-update.json", "shice-announcements.json"):
        results[name] = BUILDERS[name](sources[name])

    print("== 落盘 ==")
    diffs = 0
    for name, rel in TARGETS.items():
        path = os.path.join(out_root, rel)
        text = dump(results[name])
        old = None
        if os.path.exists(path):
            old = io.open(path, "rb").read().decode("utf-8")
        if old == text:
            print("  [一致] " + rel)
            continue
        if args.check:
            diffs += 1
            print("  [不一致] " + rel + "（--check 模式不写盘）")
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with io.open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        print("  [写入] " + rel + "  (" + str(len(text.encode("utf-8"))) + " B)")

    if args.check and diffs:
        raise SystemExit("[错误] 有 " + str(diffs) + " 个文件与生成结果不一致")
    print("完成。主源 " + MAIN_BASE + " / 备源 " + BACKUP_BASE)


if __name__ == "__main__":
    main()
