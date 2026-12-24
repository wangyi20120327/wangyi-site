# AGENTS.md —— 聚合站协作约定（任何 AI：先读本文件，再动手）

> 本仓 AI 交接体系的目标：**另一个 AI 60 秒内接手干活**。文件各司其职、内容不互抄：
> - **本文件** = 项目现状 + 红线 + 常用命令 + 接手路线（事实变了才改）
> - **HANDOFF.md** = 上一班干了什么 / 留下什么（顶卡在最上）★ 接手先读顶卡
> - **README.md** = 入口：站点是什么、怎么构建、目录结构、已知坑
> - **CLAUDE.md** 只是指向本文件的指针。
> - 别的 AI / 网页 / 子代理的结论一律先进 `findings.md`（标已证/待证），不写进本文件正文。

> **跨项目交接总纲：** 本项目的跨项目交接总纲见 ruanjian 根目录的 `AI-交接说明.md` ——
> Narvyn / 拾册 / 聚合站三个项目的版本、包、证书、托管链路与未完成事项都在那儿，跨仓改动前先读它。

## 30 秒现状（2026-12-24 复测）

| 项 | 值 |
| --- | --- |
| 项目 | 王祎软件聚合站（wangyi-site）：Narvyn 与拾册（ShiCe）两个 Android App 的**官网 + 下载页**，同时是这两个 App 的**更新清单与公告托管点** |
| 形态 | **Cloudflare Pages 静态站，仓库根即发布根**（框架预设「无」、构建命令空、输出目录 `/`）。仓库内**无** `wrangler.toml` / `package.json` / `.github/` / `_headers` / `_redirects` / `CNAME` ⇒ 部署参数属**部署后台设置**，仓库侧无从佐证 |
| 域名 | 主源 `https://eir.loc.cc` / 备源 `https://wangyi-site.pages.dev`（Pages 默认域，永远可用）。**两个域名都没出现在任何 HTML 里** —— 页面下载入口是相对路径 `/downloads/*.apk`，域名只出现在「App 端取清单 / 公告图直链」层面 |
| 页面 | 首页 `index.html`、Narvyn `apps/narvyn/index.html`、拾册 `apps/shice/index.html`、关于我 `about/index.html`（4 个 SSR 静态页 + 4 份 `_payload.json`） |
| 产物层 | Nuxt 导出的静态站（`_nuxt/`、`_i18n/`、`hdr/`、`assets/svg/`、favicon 系）。**动画 chunk 不再改**；内容层由 `tools/` 下的 Python 脚本改写 |
| 取数清单 | `narvyn/update.json`、`narvyn/announcements.json`、`shice/update.json`、`shice/announcements.json` —— **不是手写的**，由 `tools/build_release_json.py` 从 `tools/release-source/` 的四份底稿生成，`--check` 可校验一致 |
| 托管包 | `downloads/narvyn-v1.6.1.apk` 18,891,904 B（单 arm64，自有证书，sha1 `A0894AF7…4816`）、`downloads/shice-v3.5.apk` 18,653,668 B（自有证书，sha1 `E0199B87…114D`）。旧包 `downloads/narvyn-v1.5.1.apk` 已 `git rm` 删除 |
| **线上现状** | **已上线（2026-12-24 夜，提交 `77c79c6` 已推送，远端 main = `77c79c6`）**：实测 `eir.loc.cc` 与 `wangyi-site.pages.dev` 的 `/narvyn/update.json`、`/shice/update.json` 均为 `application/json`（1.6.1 / vc9 / `apkSize` 18891904 / `sha1` `A0894AF7…`；3.5 / vc14 / `apkSize` 18653668 / `sha1` `E0199B87…`），两个 APK 流式 sha1 与清单一致。⚠ 本地 `origin/main` 引用未 fetch，`git status` 仍显示领先（以远端 API 实测为准） |
| 分支 | **只有 `main` 一个分支**，`origin = https://github.com/wangyi20120327/wangyi-site.git` |
| 页面脚本依赖 | `tools/buildlib.py:14-15` 硬编码 `SRC = …\ruanjian\akaru-mirror\site`（**仓外**）与 `DST = …\ruanjian\wangyi-site`；`prepare_assets.py` 还依赖仓外的 `Narvyn/`、`Pageant/`、`ShiCe/` |
| 过程文件 | `findings.md`（已核事实，路径基于镜像站，部分结论已被后续 patch 覆盖）、`progress.md`（停在 2026-12-08）、`task_plan.md`（步骤 3/4/5/6 仍写「待办」但实际早已完成）—— **别当现状读** |

## ★★★ 长期约定（用户已拍板，别推翻）

1. **所有发布包统一用咱们自己的证书签名，禁止再用 Android Debug 证书签名。**
   - Narvyn：`narvyn/android/narvyn-release.jks`（`CN=Narvyn`，SHA-256 `780ee389…f5b5f8`）；
   - 拾册：自有 `shice-release.jks`（`CN=ShiCe`，SHA-256 `A7:06:3D:BF…3C:1D`，RSA 4096，有效期至 2056-12-15）。
   - **换证书 = 换应用身份** ⇒ 老用户必须**卸载重装**，应用数据随之清空（用户已确认接受）。
   - 证书与口令**不入库、不进文档**。本站只放包与清单，**不碰签名流程**。
2. **更新清单与公告托管在聚合站** `https://eir.loc.cc`（**主源**）/ `https://wangyi-site.pages.dev`（**备用源**）——
   **主源在前、备用源在后**；**公告与更新清单独立成源**；两个 App 内已无「更新源」设置项（2026-12-24 下线），内部多源/覆盖机制保留；
   **App 内置兜底公告已删除**（全源失败且无缓存时明确提示连不上，不再自带假公告）。
   本站的职责就是**把这两份数据按上面的顺序摆好**。
3. **push 前先问用户（push = 上线）。** 2026-12-24 夜已获用户明确指令「把这两个包给推上去吧」，`77c79c6` 已推送上线；之后再推仍需先问。

## 60 秒接手路线

0. 读跨项目总纲 `C:\Users\111\Desktop\ruanjian\AI-交接说明.md`（三个项目的版本/包/证书/托管/待办）。
1. 读本文件（你在做的事）。
2. 读 `HANDOFF.md` **顶卡**：上一班改了什么 / 验证到什么程度 / 开放项按优先级排好了。
3. 读 `README.md` 的「怎么构建与运行」与「已知问题与坑」。
4. 改清单/公告 → 看 `tools/release-source/README.md`（底稿来历与刷新方式）。
5. 别的 AI / 网页 / 子代理给你的结论 → 一律先进 `findings.md`（标已证/待证），不写进本文件正文。

## 绝对红线（违反 = 直接伤线上或毁掉可复现性）

1. 🔴 **push = 上线。** 本站没有构建步骤、没有预览环境隔离：推 `main` 就是换线上内容。
   **没得到用户明确指示不要 push**。要试错先本地起静态服务器验，别拿 push 当试错手段。
2. 🔴 **四个清单/公告 JSON 只能改底稿再生成。** 产物在 `narvyn/`、`shice/` 下；
   真源在 `tools/release-source/`。直接手改产物 ⇒ 下次跑脚本被覆盖，且 `--check` 退出码非 0。
3. 🔴 **页面脚本就地覆盖，且依赖仓外绝对路径。** `build_home.py` / `build_app_page.py` /
   `build_about.py` 都直接 `open(...,"w")` 覆盖 `index.html`、`apps/*/index.html`、
   `about/index.html` 及其 payload，**无备份、无 dry-run、无 `--check`**。
   跑之前 `git status` 确认干净，跑完 `git diff` 看改了什么。
   `akaru-mirror` 不在 ⇒ 页面脚本跑不起来（`build_release_json.py` 不受影响，它只吃仓内底稿）。
4. 🔴 **改文案必须三处同步**：HTML SSR 文本 ＋ HTML 内联 `__NUXT_DATA__` ＋ `_payload.json`。
   漏一处 ⇒ hydration 把内容覆盖回去。
5. 🔴 **不改 `_nuxt/*.js` 动画 chunk。** 条件渲染、`--is-first-slice` 之类的计算都在 chunk 里；
   真要改区块用 `tools/patch_*.py` 那套补丁脚本。
6. 🔴 **新增/改名路由必须同步 `_nuxt/builds/meta/*.json` 的 prerendered 清单**
   （现值 `["/", "/about", "/apps/narvyn", "/apps/shice"]`），否则客户端去请求不存在的
   `_payload.json` → 空白页。用 `tools/patch_build_meta.py`。
7. 🔴 **禁 `git add -A`。** 本仓已跟踪 230 个文件、含多个 ~18 MB 的 APK，一次误 add 会把临时文件
   或大文件带进提交。**按名 `git add`**。
8. 🔴 **Pages 单文件上限 25 MiB。** 超限会让整次部署回滚到旧版。当前两个包都在限内
   （Narvyn 18,891,904 B ≈ 18.0 MiB 单 arm64；拾册 18,653,668 B）；换包后先核大小再推。
9. 🔴 **`/assets/*` 在 Pages 上是 immutable（缓存一年）。** 换图**必须换文件名**；
   同名覆盖不会立刻生效。
10. 🔴 **SPA 回落：路径不存在也返回 200 + `text/html`。** 判断资源在不在**看 Content-Type**，
    别拿状态码当判据。App 侧同理：解析失败就换下一个源。
11. 🔴 **版本常量与底稿要两处同改。** `tools/build_release_json.py` 顶部
    `NARVYN_VERSION_NAME/CODE`、`SHICE_VERSION_NAME/CODE` 与底稿版本不一致 ⇒ 脚本**直接报错**。
    脚本**不擅自递增**版本号。
12. ★ **换包后必须重跑 `build_release_json.py`。** 拾册的 `sha1`/`apkSize` 按实际 APK 现算；
    Narvyn 的 `sha1`/`apkSize` 是**底稿写死 + 脚本核对** ⇒ 换 Narvyn 包要**手改底稿**。
13. ★ **公告外链自己验 200。** 公告图必须**先落进 `assets/img/narvyn/`（同名同字节）**，
    再把脚本里 `OLD_IMG_PATTERN` 的后缀范围扩开；不扩范围直链会留在老站，老站一下线图墙就烂。
14. ★ **不擅自删除「看起来没用」的文件。** `assets/svg/` 里 29 个同尺寸占位图标、
    `hdr/env-studio.exr`、`_i18n/` 都在「待确认是否可清理」清单里，
    **属可清理候选，不是已确认垃圾** ⇒ 要删先问负责人。
15. ★ **不删别人留下的记录。** 发现别人写错了，追加一条更正说明，别改他的原文。
16. ★ **不改全局 Git 配置 / PATH / IDE 设置**（未确认前）；不用 `--no-verify`、不删文件跳校验。

## 常用命令

```powershell
# 四个清单/公告 JSON：生成 / 校验 / 联网拉老站底稿
python tools/build_release_json.py
python tools/build_release_json.py --check          # 只比对不写盘；不一致 exit 1
python tools/build_release_json.py --online         # 忽略仓内底稿，直接拉老站
python tools/build_release_json.py --source-dir D   # 指定别的底稿目录

# 页面（就地覆盖，跑前先 git status）
python tools/build_home.py
python tools/build_app_page.py                     # 两个 App 页
python tools/build_app_page.py narvyn
python tools/build_app_page.py shice
python tools/build_about.py

# 其它
python tools/make_home_cards.py      # 首页卡片图 1920x1080
python tools/make_covers.py          # App 封面图
python tools/make_feature_shots.py   # 特性图 1200x573
python tools/patch_build_meta.py     # 同步 prerendered 路由清单
```

**`--check` 的退出码就是判据**：全部一致 exit 0；任一不一致或中途硬失败 exit 1。
别只看 stdout。

## 交接协议（每班 AI 收尾必做，按顺序）

1. **`HANDOFF.md` 顶部加一张卡**（模板在文件头）：做了什么（文件级）/ 怎么验的、什么没验（写「未验证」）/
   现场快照（commit、产物、异常状态）/ 开放项按优先级 / 踩到的新坑。**只写事实，每条带 路径:行号；
   推测标「未证实」。**
2. 别的 AI、网页、子代理给你的结论 → 一律先进 **`findings.md`**（标已证/待证），不写进 HANDOFF 正文。
3. 踩到新坑记进本文件「绝对红线」或 `README.md` 的「已知问题与坑」，别散落；
   改了工程事实（脚本用法、清单结构、线上现状）同步对应文件。
4. 提交：**按名 `git add`（禁 `-A`）** → commit。
   **无待拍板事项且用户明确要求推送时才 push；当前用户要求暂不 push ⇒ 只 commit 本地。**
5. 防文档腐烂三禁：**断言不带出处不许写；删功能不删它的描述不许做；未实测不许写成结论。**

## 写作格式

### `HANDOFF.md`

```markdown
**最后更新：** YYYY-MM-DD HH:mm · by <署名>
**项目阶段：** <一句话概括>

## 当前状态
<两三句话，说清现在是什么样子>

## 已完成
- [x] 事项

## 进行中（接手请注意）
- [ ] 事项 —— 卡在哪 / 做到几分

## 下一步该做什么
1. 具体到可执行的动作

## 坑与注意事项
- 踩过的坑、未验证的猜测（未验证的必须标注）
```

### 工作规则

1. **署名** —— 每条记录写清是谁写的（如 `MCode（MiniMax Code）`），出问题能追溯。
2. **时间戳** —— 统一 `YYYY-MM-DD HH:mm`（本地时间）。没时间戳的记录视为无效。
3. **不确定就标明** —— 拿不准的事、没验证的猜测，明确写「未验证」，别当成结论留给下一个人。
4. **保持简短** —— 交接文档是给人和 AI 快速扫的，不是作文。单条记录控制在 10 行以内。
5. **★ 语言：全程中文，含「思考过程」** —— 用户 2026-10-06 明确要求。
   回答/文档用中文是底线；**内部推理（thinking / 思考过程）也必须用中文**。
6. **单一事实源** —— 同一件事只在一处写权威值，别处只做指针。
   （例：版本号权威在 `tools/build_release_json.py` 顶部常量 + 底稿；页面上的版本号是
   `tools/build_home.py` 的 `FEATURED`，属副本，改一处要记得改另一处。）

## 文件地图

```text
wangyi-site/
├── AGENTS.md              ← 本文件：总规则（所有 AI 必读）
├── CLAUDE.md              ← 指向本文件，给 Claude Code 用
├── README.md              ← 入口：站点是什么、怎么构建、目录结构、已知坑
├── HANDOFF.md             ← 交接看板：现在在哪、下一步做什么
├── 会话交接.md            ← 2026-12-24 夜修复轮的会话交接单（改网站代码前先读）
├── index.html + _payload.json          ← 首页（build_home.py 生成）
├── about/index.html + _payload.json    ← 关于我（build_about.py 生成）
├── apps/narvyn|shice/index.html + _payload.json  ← 两个 App 页（build_app_page.py 生成）
├── narvyn/                ← Narvyn 的更新清单 + 公告清单
├── shice/                 ← 拾册的更新清单 + 公告清单
├── downloads/             ← APK（2 个：narvyn-v1.6.1 / shice-v3.5）
├── assets/img/narvyn/     ← 公告图墙用图
├── assets/svg/            ← 模板遗留图标（疑似占位，待确认）
├── cdn.sanity.io/images/zvxprgaj/production/  ← App 截图/卡片图（本地目录，刻意复刻 Sanity 路径）
├── _nuxt/                 ← Nuxt 静态产物（运行时必须加载，但别改）
├── _i18n/  hdr/           ← 空 locale 消息 / HDR 环境贴图
├── tools/                 ← ★ 全部改写脚本
│   ├── buildlib.py        ←   payload/HTML 同步改写底座（硬编码 SRC/DST 绝对路径）
│   ├── build_home.py  build_app_page.py  build_about.py
│   ├── build_release_json.py  ←   四个清单/公告 JSON 生成器（唯一带 --check）
│   ├── push_via_api.py    ←   git 不通时走 GitHub Git Data API 推送 main
│   ├── patch_*.py  make_*.py  prepare_assets.py  scan_logo.py  extract_glyphs.py
│   └── release-source/    ←   ★ 四份底稿 + README（生成脚本的输入）
├── findings.md  progress.md  task_plan.md   ← 过程文件（部分已过时）
└── .gitignore             ← 只有 __pycache__/ 与 *.pyc
```

## 禁忌

- 不要删除或清空 `.git/`
- 不要在没更新 `HANDOFF.md` 的情况下结束工作
- 不要删除别人留下的记录，哪怕你认为它是错的
- 不要用 `git push` 换线上（推 = 上线）
- 不要手改 `narvyn/`、`shice/` 下的四个 JSON 产物
- 不要手改 `_nuxt/*.js`
- 不要在本轮里删旧包、补 manifest 图标、删 `assets/svg/` 等占位资源（待负责人确认）
