# 王祎软件聚合站（wangyi-site）

Cloudflare Pages 静态站：**Narvyn** 与 **拾册（ShiCe）** 两个 Android App 的官网与下载页，
同时也是这两个 App 的**更新清单与公告托管点**。

| 项 | 值 |
| --- | --- |
| **线上主源** | `https://eir.loc.cc` |
| **线上备用源** | `https://wangyi-site.pages.dev` |
| **源仓库** | `https://github.com/wangyi20120327/wangyi-site`（本地 `C:\Users\111\Desktop\ruanjian\wangyi-site`） |
| **部署形态** | Cloudflare Pages **从仓库根直接部署**：框架预设「无」、构建命令**空**、输出目录 `/` |
| **站点品牌** | 王祎（首页标题「王祎 · 软件作品集」） |
| **页面** | 首页 `index.html` ／ Narvyn `apps/narvyn/index.html` ／ 拾册 `apps/shice/index.html` ／ 关于我 `about/index.html` |
| **跨项目总纲** | **本项目的跨项目交接总纲见 ruanjian 根目录的 `AI-交接说明.md`**（Narvyn / 拾册 / 聚合站三个项目的版本/包/证书/托管/待办都在那儿，**先读它**） |

> ⚠ **仓库里是什么，线上就是什么。** 本站没有构建步骤：Pages 只是把仓库根当静态文件目录发出去。
> 所以 **push = 上线**，不存在「先构建再部署」这道缓冲。

---

## 我该先读哪一份

| 你要做的事 | 读这份 |
| --- | --- |
| 第一次来 / 想搞懂这站是什么、怎么改 | **`README.md`（本文件）** |
| 要动手改东西（脚本、页面、清单、素材） | **`AGENTS.md`** ★ 先看红线 |
| 上一班干了什么、现在卡在哪、还有什么待拍板 | **`HANDOFF.md`** ★ 顶卡在最上 |
| Claude 系工具 | **`CLAUDE.md`**（只是指向 `AGENTS.md` 的指针） |
| 想知道聚合站之外的另一半（Narvyn、拾册、三个项目的共同约定） | **`C:\Users\111\Desktop\ruanjian\AI-交接说明.md`**（跨项目交接总纲） |
| 四个清单 / 公告 JSON 的底稿来历 | `tools/release-source/README.md` |

---

## 技术栈与分层

| 层 | 是什么 | 说明 |
| --- | --- | --- |
| **产物层** | Nuxt 导出的静态站（`_nuxt/`、`_payload.json`、`_i18n/`、`hdr/`、`assets/svg/`、favicon 系） | **动画 chunk 不再改**；站点骨架来自一份镜像模板 |
| **内容层** | `tools/` 下的 Python 改写脚本 | 改文案 / 图片 / 页面时走这里，不手改 chunk |
| **托管层** | Cloudflare Pages + 自定义域 `eir.loc.cc` | 仓库根即输出目录 |
| **分发层** | `downloads/`（APK）、`narvyn/` `shice/`（清单与公告 JSON） | 给两个 App 的「检查更新 / 拉公告」取数用 |

**内容必须三处同步**：HTML SSR 文本 ＋ HTML 内联 `__NUXT_DATA__` ＋ `_payload.json`。
只改一处的话，Nuxt hydration 会把改过的内容覆盖回去（`tools/buildlib.py` 头部约束）。

---

## 怎么构建与运行

### 1) 页面（首页 / 两个 App 页 / 关于我）

改页面**不走 CI，也不走 Pages**，走本地脚本：

```powershell
python tools/build_home.py         # 首页 → index.html + _payload.json
python tools/build_app_page.py     # 两个 App 页都生成 → apps/narvyn|shice/index.html + _payload.json
python tools/build_app_page.py narvyn   # 只生成 Narvyn 页
python tools/build_app_page.py shice    # 只生成拾册页
python tools/build_about.py        # 关于我 → about/index.html + _payload.json
```

三个生成器**都没有参数校验、没有 `--check`、没有 dry-run、没有备份**，一跑即就地覆盖
（写盘点：`build_home.py:1255/414`、`build_app_page.py:590/360`、`build_about.py:583/296`）。

🔴 **这些脚本是就地覆盖**，直接把产物写回仓库根；没有 dry-run、没有备份。
跑之前先 `git status` 确认干净，跑完用 `git diff` 看改了什么。

🔴 **重建依赖仓外的绝对路径镜像源**：`tools/buildlib.py:14-15`

```python
SRC = r"C:\Users\111\Desktop\ruanjian\akaru-mirror\site"   # 模板源，在仓外
DST = r"C:\Users\111\Desktop\ruanjian\wangyi-site"            # 产物落点＝本仓
IMG_DIR = os.path.join(DST, "cdn.sanity.io", "images", "zvxprgaj", "production")
```

换机器 / 改目录 ⇒ 先改这两行。`akaru-mirror` 不在 ⇒ 页面脚本跑不起来
（`build_release_json.py` 不受影响，它只吃仓内底稿）。

### 2) 四个更新清单 / 公告 JSON

这四个文件**不是手写的**，由脚本从底稿生成：

```powershell
python tools/build_release_json.py            # 用仓内底稿 tools/release-source/ 生成四个产物
python tools/build_release_json.py --check    # 只校验现网文件与生成结果是否一致，不写盘
python tools/build_release_json.py --online   # 忽略仓内底稿，直接联网拉老站底稿
```

**`--check` 的准确语义**（读 `tools/build_release_json.py:342-399`）：

- 逐个文件把「重新生成的结果」与「仓库里的现文件」做**逐字节**比对（序列化 = `json.dumps(indent=2, ensure_ascii=False) + "\n"`）；
- 一致 → 打印 `[一致] <相对路径>`；
- 不一致 → 打印 `[不一致] <相对路径>（--check 模式不写盘）`，**不写盘**；
- 全部一致 → 打印「完成。主源 … / 备源 …」，**exit 0**；
- 任一不一致 → 结尾 `raise SystemExit("[错误] 有 N 个文件与生成结果不一致")`，**退出码非 0**；
- 底稿缺失 / 取不到 / 不是合法 JSON / 版本常量与底稿对不上 → **直接报错退出，不写半成品**。

⇒ `--check` 适合当 CI 门禁：**退出码即判据**，别只看 stdout。

---

## 目录结构

```text
wangyi-site/
├── index.html              ← 首页（199 KB，build_home.py 生成）
├── _payload.json           ← 首页 payload（改文案必须同改）
├── about/
│   ├── index.html          ← 关于我（build_about.py 生成）
│   └── _payload.json
├── apps/
│   ├── narvyn/index.html + _payload.json   ← Narvyn 介绍页
│   └── shice/index.html + _payload.json    ← 拾册介绍页
├── narvyn/                 ← ★ 给 Narvyn App 取数
│   ├── update.json         ←   更新清单
│   └── announcements.json  ←   公告清单（{"items": [...]}）
├── shice/                  ← ★ 给拾册 App 取数
│   ├── update.json         ←   更新清单
│   └── announcements.json  ←   公告清单（JSON 裸数组）
├── downloads/              ← APK 分发（2 个，均已上线）
│   ├── narvyn-v1.6.1.apk   ←   18,891,904 B / sha1 `A0894AF7…4816`（单 arm64，自有证书）
│   └── shice-v3.5.apk      ←   18,653,668 B / sha1 `E0199B87…114D`（自有证书）
├── assets/
│   ├── img/narvyn/         ←   公告图墙用图（shot-home / shot-downloads / shot-emulator .webp）
│   └── svg/                ←   图标与箭头等
├── cdn.sanity.io/images/zvxprgaj/production/   ← 应用截图与首页卡片图
├── _nuxt/                  ← Nuxt 静态产物（chunk / 字体 / GLB）——不改，但页面运行时必须加载它
│                            builds/meta/*.json = 路由预渲染契约（见坑 14）
├── _i18n/  hdr/            ← 多语言骨架 / 环境贴图
├── site.webmanifest  favicon.*  apple-touch-icon.png
├── tools/                  ← ★ 全部改写脚本 + 底稿
│   ├── buildlib.py         ←   payload / HTML 同步改写底座
│   ├── build_home.py  build_app_page.py  build_about.py
│   ├── build_release_json.py  ←   四个清单/公告 JSON 的生成器
│   ├── patch_home_cards.py  patch_chunks.py  patch_logo.py  patch_build_meta.py
│   ├── make_home_cards.py  make_covers.py  make_feature_shots.py  prepare_assets.py
│   ├── scan_logo.py  extract_glyphs.py  letters.json  glyphs.json
│   └── release-source/     ←   ★ 四份底稿 + README（生成脚本的输入）
├── findings.md  progress.md  task_plan.md   ← 过程文件（进度/计划/查证）
└── .gitignore              ← 只有 __pycache__/ 与 *.pyc
```

---

## 四个清单 / 公告 JSON 到底管什么

| 路径 | 是什么 | 谁来读 | 顶层结构 |
| --- | --- | --- | --- |
| `narvyn/update.json` | Narvyn 的更新清单 | **Narvyn 仓** `narvyn/lib/update_service.dart` 的 `UpdateManifest.tryParse` | 对象 |
| `narvyn/announcements.json` | Narvyn 的公告清单 | **Narvyn 仓** `narvyn/lib/announcements.dart` 的 `Announcement.fromJson` | `{"items": [...]}` |
| `shice/update.json` | 拾册的更新清单 | **拾册仓** `app/src/main/java/com/example/ShiCe/update/UpdateManifestParser.kt` | 对象 |
| `shice/announcements.json` | 拾册的公告清单 | **拾册仓** `app/src/main/java/com/example/ShiCe/update/Announcement.kt` 的 `AnnouncementParser` | **JSON 裸数组** |

⚠ **两边结构不一样**：Narvyn 公告是「对象包数组」，拾册公告是「裸数组」；别照抄格式。

⚠ **字段名也不一样**：Narvyn 清单用 `url` / `urlBackup` / `forceUpdate` / `notes`；
拾册清单用 `apkUrl` / `updateLog` / `force`，**拾册清单结构里没有备用地址字段**
（App 端只认 `versionCode/versionName/apkUrl/updateLog/force`），
所以拾册的备用源只能放在 App 端的候选源清单里（拾册仓 `app/src/main/java/com/example/ShiCe/update/UpdateConfig.kt` 的
`DEFAULT_MANIFEST_URLS`），**不写进这个 JSON**。

### 底稿 → 产物的链路

```text
tools/release-source/narvyn-update.json        ──→  narvyn/update.json
tools/release-source/narvyn-announcements.json ──→  narvyn/announcements.json
tools/release-source/shice-update.json         ──→  shice/update.json
tools/release-source/shice-announcements.json  ──→  shice/announcements.json
```

脚本做的改写（**只改这些，别的照抄底稿**）：

1. 下载地址一律指向聚合站，**主源在前、备用源在后**：
   `https://eir.loc.cc/downloads/<APK>` → `https://wangyi-site.pages.dev/downloads/<APK>`；
2. Narvyn 清单：`url` = 主源，`urlBackup` = 备源；
3. 拾册清单：`apkUrl` = 主源（无备用字段，见上）；
4. **版本号照抄底稿**，脚本不擅自递增；脚本顶部常量（`NARVYN_VERSION_NAME/CODE`、
   `SHICE_VERSION_NAME/CODE`）与底稿不一致时**直接报错** ⇒ 发版流程 = 先改常量，再跑脚本；
5. 公告条目除排除清单外**一条不删不改**，只改写指向老站的图片直链
   （老站 `narvyn.pages.dev/assets/img/*.webp` → 聚合站 `assets/img/narvyn/*`）；
6. **拾册清单的 `sha1` / `apkSize` 按 `downloads/` 里的实际 APK 现算**（不从底稿照抄）；
   Narvyn 清单的 `sha1` 保留底稿值但按实际 APK 校验。
   ⇒ **换包后必须重跑脚本**，否则清单里的校验值会与实际包对不上。

### 公告排除清单

脚本里 `EXCLUDED_ANNOUNCEMENT_IDS` 写死了 `p-2026-10-07-clock`
（《听 100 万遍〈反方向的钟〉能回到国庆前吗？》）：它是**实测性质的弹窗公告**，
正文自称「实验记录」、个人向视频、每次冷启动都弹、视频挂的 `gh.zwy.one` 反代实测不可用。
**规则写死在脚本里 ⇒ 重跑脚本不会把它生成回来**。

---

## 自定义域 `eir.loc.cc` 的 Cloudflare 接入

> ⚠ **仓库里没有任何域名配置文件**（无 `CNAME`、无 `wrangler.toml`、无 `_headers` / `_redirects`），
> 域名与 Pages 部署参数属 **Cloudflare 后台设置**，仓库侧无从佐证。下面是接入要点（标准流程），
> **实际值以后台为准**。

**zone 与 DNS 记录要点**

1. **zone**：`eir.loc.cc` 是 `loc.cc` 的子域。要么在 `loc.cc` 的 zone 里加一条 `eir` 的
   CNAME 记录，要么把 `eir.loc.cc` 单独委派成子 zone（NS 委派）。**两种做法只能选一种**，
   否则同名记录冲突。
2. **Pages 侧**：Cloudflare → Workers & Pages → 项目 `wangyi-site` → **Custom domains** →
   添加 `eir.loc.cc`。Pages 会自动给出/创建一条指向本项目 Pages 的记录。
3. **记录类型**：`CNAME` → 目标 `wangyi-site.pages.dev`。
   **同一个名字上不要再放 A / AAAA / 其它记录**（CNAME 与其它记录互斥）。
4. **代理状态**：自定义域必须保持 **「已代理」（橙云）**。关掉代理（灰云）会让
   Pages 的自定义域绑定失效（Pages 只认橙云流量）。
5. **TTL**：别设成异常长的值。切源 / 换包时，旧 TTL 会让客户端继续命中旧内容。
6. **备用域 `wangyi-site.pages.dev`** 是 Pages 默认域，**永远可用**，不需要任何 DNS 配置。
   它与自定义域指向同一份产物 ⇒ 主源挂了走备源时内容一致。

**验证口径**：`curl -sI <url>` 看 **Content-Type**。
站点有 SPA 回落（见下方坑 4），**路径不存在也会返回 200 + `text/html`**，
所以「200」不等于「文件在」——必须看 Content-Type 是不是 `application/json` /
`application/vnd.android.package-archive`。

---

## 当前版本与发布方式

### 线上现状（2026-12-24 夜推送后实测，已上线）

| 资源 | 线上实际（主源 `eir.loc.cc`，备源 `wangyi-site.pages.dev` 一致） |
| --- | --- |
| `/narvyn/update.json` | **200 + `application/json`**，1.6.1 / vc 9，`apkSize` 18891904，`sha1` `A0894AF7…`，`urlBackup` 指向备源 |
| `/narvyn/announcements.json` | 200 + JSON，**3 条**（`p-2026-10-22-rollback` 已列入脚本排除清单剔除） |
| `/shice/update.json` | **200 + `application/json`**，3.5 / vc 14，`apkSize` 18653668，`sha1` `E0199B87…`，`updateLog` 含第 6 条 |
| `/shice/announcements.json` | 200 + JSON |
| `/downloads/narvyn-v1.6.1.apk` | 200 + APK，**18,891,904 B**，流式 sha1 = `A0894AF7…`（单 arm64，自有证书 `CN=Narvyn`） |
| `/downloads/shice-v3.5.apk` | 200 + APK，**18,653,668 B**，流式 sha1 = `E0199B87…`（自有证书 `CN=ShiCe`） |
| `/downloads/narvyn-v1.5.1.apk` | 源站已删（`git rm`）；⚠ CF 边缘缓存未过期时旧链仍可能命中 APK |

- 提交 `77c79c6` 已推送上线（远端 main = `77c79c6`）；本地 `origin/main` 引用未 fetch，`git status` 仍显示领先。
- 旧包 `downloads/narvyn-v1.5.1.apk` 已删除；Narvyn App 的内置兜底下载地址已改指 1.6.1 新包（主源 + 备源）。
- 内置 5 本教材 PDF **不在本站**，统一托管在 `https://github.com/wangyi20120327/downloads`（Release `shice-newtext-2026-11`）。

页面里的下载入口是**相对路径**（`/downloads/narvyn-v1.6.1.apk`、`/downloads/shice-v3.5.apk`），
两个域名下都能下到 ⇒ 换域名不用改页面。**两个域名只出现在「App 端取清单 / 公告图直链」层面。**
App 侧多源回退最终落到老站：

| App | 老站（末位备用源）实际返回 |
| --- | --- |
| Narvyn | `https://narvyn.pages.dev/update.json` → **1.5.1 / versionCode 7**（未动） |
| 拾册 | `https://pageants.pages.dev/update.json` → **3.5 / versionCode 14**，指向旧 Debug 签名包（未动） |

### 发版流程（改版本 / 换包）

1. 出包（**在各自的项目仓里做**，不在本站）：Narvyn 见其 README，拾册见其 README；
2. 把新包按命名放进本站 `downloads/`（如 `narvyn-v1.6.1.apk`、`shice-v3.5.apk`）；
3. 改 `tools/build_release_json.py` 顶部的版本常量与 APK 文件名常量；
4. 改 `tools/release-source/` 里对应底稿的版本号 / 更新日志 / 公告；
5. `python tools/build_release_json.py` 生成四个产物；
6. `python tools/build_release_json.py --check` 复核一致（退出码 0 才算过）；
7. 按名 `git add`（**禁 `git add -A`**）→ commit → **push 即上线**。

---

## 已知问题与坑

1. 🔴 **push = 上线。** Pages 无构建步骤、无预览环境隔离；推 main 就是换线上内容。
   要「先看再上」就得先本地起静态服务器验，别拿 push 当试错手段。
2. 🔴 **Pages 单文件上限 25 MiB。** 超限会让整次部署回滚到旧版。当前两个包都在限内：
   `narvyn-v1.6.1.apk` 18,891,904 B（≈18.0 MiB，单 arm64；旧双架构包 31,023,129 B 已弃用）、
   `shice-v3.5.apk` 18,653,668 B。换包后先核大小再推。
3. 🔴 **`/assets/*` 在 Pages 上是 immutable（缓存一年）。** 换图**必须换文件名**，
   同名覆盖不会立刻生效。
4. 🔴 **SPA 回落：路径不存在也返回 200 + `text/html`（首页 HTML）。**
   （未 push 前实测 `/narvyn/update.json`、`/downloads/narvyn-v1.6.1.apk` 等全是这种回落；
   现已上线返回正确 Content-Type，但机制不变。）**App 侧绝不能把「200」当成功**，必须解析失败就换下一个源
   （两个 App 的实现都是「空响应 / 校验失败 = 该源失败，回退下一个」）。
5. 🔴 **四个 JSON 只能改底稿再生成。** 直接手改 `narvyn/update.json` 等产物，
   下次跑脚本会被覆盖，且 `--check` 会红。改 `tools/release-source/` 里的底稿。
6. 🔴 **页面脚本就地覆盖，且依赖仓外绝对路径。** `tools/buildlib.py` 的 `SRC` 指向
   `C:\Users\111\Desktop\ruanjian\akaru-mirror\site`；没这个目录页面脚本跑不起来。
   跑之前先 `git status`，跑完看 `git diff`。
7. 🔴 **改文案必须三处同步**：HTML SSR 文本 ＋ 内联 `__NUXT_DATA__` ＋ `_payload.json`。
   漏一处 → hydration 把内容覆盖回去。
8. 🔴 **动画 chunk（`_nuxt/*.js`）不要改。** 首页奖项区块等条件渲染靠 chunk 里的
   `--is-first-slice` 之类计算；真要改区块，用 `tools/patch_*.py` 那套补丁脚本，
   别手改 chunk。
9. ★ **站外链接会腐烂。** 公告正文里的外链（视频、图片）发之前自己先验 200。
   公告图墙的图片**必须先落进 `assets/img/narvyn/`（同名同字节）**，
   再把脚本里 `OLD_IMG_PATTERN` 的后缀范围扩开；**不扩范围的话直链会留在老站**，
   老站一下线图墙就烂。
10. ★ **首页的 App 版本号是硬编码在脚本里的**：`tools/build_home.py` 的 `FEATURED`
    里写着 `date="v1.6.1"` / `date="v3.5"`。发版要改这里，再跑 `build_home.py`。
11. ★ **老站还在线但停在旧版**（`narvyn.pages.dev` = 1.5.1/`v7`，
    `pageants.pages.dev` = 拾册 3.5/`v14` 指向 Debug 签名包）。它们是 App 当前的**末位备用源**，
    老站下线前 App 的取数链是完整的；下线后必须先把聚合站推上去，否则 App 会全源失败。
12. ★ **禁 `git add -A`。** 本仓已跟踪 230 个文件，含多个 ~18 MB 的 APK；
    一次误 add 会把临时文件或大文件带进提交。
13. ★ **路由预渲染契约在 `_nuxt/builds/meta/*.json`**：现值
    `["/", "/about", "/apps/narvyn", "/apps/shice"]`。新增或改名路由必须同步改它
    （`tools/patch_build_meta.py` 就是干这个的），否则客户端会去请求不存在的 `_payload.json` → 空白页。
14. ★ **`site.webmanifest` 引用的两个图标不存在**：manifest 里声明了
    `/web-app-manifest-192x192.png` 与 `/web-app-manifest-512x512.png`，仓库里没有这两个文件
    （顶层只有 `apple-touch-icon.png` 与 `favicon*`）⇒ 装成 PWA 时图标 404。
    manifest 里的 `name` 也还是原站名 `Akaru`。
15. ★ **`cdn.sanity.io/` 不是 CDN，是本地静态目录**：它刻意复刻 Sanity 的 URL 结构
    `/cdn.sanity.io/images/zvxprgaj/production/{id}-{w}x{h}.webp`，
    让 Nuxt 运行时的图片 builder 按 payload 里的 `asset.id/width/height` 拼地址，
    **这样就不用改 chunk**。别去「优化」这个目录结构。
16. ★ **`_nuxt/` 是第三方构建产物（半源半残留）**：页面运行必须加载它，
    但它不是本仓生成的、模板真源在仓外。改内容走 `tools/` 脚本，别手改 chunk。
17. ★ **几处待清理的候选（都需负责人确认，别自己动）**：
    `assets/svg/` 里 29 个尺寸完全相同（各 2,679 B）的模板占位图标；
    `hdr/env-studio.exr`（只被已删除的 Awards 区块引用，是否仍被加载未确认）；
    `_i18n/` 是空 locale 消息文件（`{"en":{}}` / `{"fr":{}}`），属占位残留。
18. ★ **两个 App 的清单维护规则不一样**：
    拾册的 `sha1` / `apkSize` 由脚本**按实际 APK 现算覆盖**；
    Narvyn 的 `sha1` / `apkSize` 是**底稿写死 + 脚本核对，不符即报错** ⇒
    换 Narvyn 包时必须**手改底稿** `tools/release-source/narvyn-update.json`，别指望脚本替你算。
19. ★ **公告正文会过期**：`narvyn/announcements.json` 里那条 `p-2026-10-22-rollback`
    仍写着「网络版已退回 1.5.1」，而站上挂的已是 1.6.1 ⇒ 推送前应核对公告正文与实际线上版本是否一致。
20. ★ **仓库根的 `findings.md` / `progress.md` / `task_plan.md` 是过程文件**，
    其中 `task_plan.md` 仍停在 2026-12-08 的「待办」阶段（素材准备、内容重写等其实早已完成），
    **别把它当现状读**；现状看本 README 与 `HANDOFF.md`。

---

## 相关文档索引

| 文件 | 管什么 | 什么时候读 |
| --- | --- | --- |
| `..\AI-交接说明.md`（ruanjian 根目录） | 跨项目交接总纲：三个项目的版本/包/证书/托管/待办 | **接手第一步** |
| `README.md` | 入口：是什么、怎么构建、目录结构、已知坑 | 第一次来 |
| `AGENTS.md` | 协作约定、红线、常用命令、文件地图 | 动手改东西之前 |
| `CLAUDE.md` | 给 Claude 系工具的指针 | Claude 系 |
| `HANDOFF.md` | 当前进展、线上现状、开放项、坑 | 接手第一份 |
| `tools/release-source/README.md` | 四个 JSON 的底稿来历与刷新方式 | 改清单 / 公告之前 |
| `findings.md` | 查证到的事实与判据（不可信区结论先证伪再用） | 引用结论之前 |

---

技术支持：开发者微信 **wangyi403346402**。
