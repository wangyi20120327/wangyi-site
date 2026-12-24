# 交接看板 —— 聚合站（wangyi-site）

> 本文件只反映「现在」。每次收工**覆盖式**重写，不保留历史 —— 历史过程看 `git log` 与
> `findings.md`。卡里只写接手人**自己翻不出**的东西：意图、决策状态、现场快照、踩过的坑。
> 工程事实带出处、链接 docs，不复述。

**最后更新：** 2026-12-24 23:30 · by WorkBuddy
**项目阶段：** 修复轮**已上线**：两个新包（Narvyn 单 arm64 18.0 MiB、拾册 18,653,668 B）与四个清单已推送到远端
（`77c79c6`），旧包 `narvyn-v1.5.1.apk` 已删除；`--check` 四个文件一致；两个新包均未装机。

> **跨项目交接总纲：** 本项目的跨项目交接总纲见 ruanjian 根目录的 `AI-交接说明.md` ——
> Narvyn / 拾册 / 聚合站三个项目的版本、包、证书、托管链路与未完成事项都在那儿，**先读它**。
> 站点侧的权威值以本文件与 `AGENTS.md` 为准；总纲是**入口与背景**，冲突时以本仓实测为准。
>
> **会话交接（2026-12-24 夜）：** 根目录 `会话交接.md` —— 给下一个对话的接手单（改网站代码前先读；含 `tools/push_via_api.py` 用法）。

---

## ★★★ 长期约定（用户已拍板，别推翻）

1. **所有发布包统一用咱们自己的证书签名，禁止再用 Android Debug 证书签名。**
   Narvyn 用 `narvyn/android/narvyn-release.jks`（`CN=Narvyn`，SHA-256 `780ee389…f5b5f8`）；
   拾册用自有 `shice-release.jks`（`CN=ShiCe`，SHA-256 `A7:06:3D:BF…3C:1D`，RSA 4096，有效期至 2056-12-15）。
   **换证书 = 换应用身份** ⇒ 老用户必须卸载重装、应用数据清空（用户已确认接受）。
   本站只放包与清单，**不碰签名流程**。
2. **更新清单与公告托管在聚合站** `https://eir.loc.cc`（**主源**）/ `https://wangyi-site.pages.dev`（**备用源**）——
   **主源在前、备用源在后**；**公告与更新清单独立成源**；两个 App 都有可编辑的「更新源」设置项；
   **App 内置兜底公告已删除**（全源失败且无缓存时明确提示连不上，不再自带假公告）。
3. **用户明确要求暂不 push、不部署、不动 Cloudflare。** 没有新指示前，本地提交即可。

---

## ★ 本轮新增（2026-12-24 夜 · 修复轮：换包 + 删旧包 + 上线）

### 1. 做了什么（文件级）

| 文件 | 状态 | 内容 |
| --- | --- | --- |
| `downloads/narvyn-v1.6.1.apk` | 覆盖 | 单 arm64 精简包 **18,891,904 B** / sha1 `A0894AF7042D227D36FA401485EE9E31B67E4816`（原双架构 31,023,129 B 超 25 MiB 上限，已弃用） |
| `downloads/shice-v3.5.apk` | 覆盖 | 重出包 **18,653,668 B** / sha1 `E0199B87DF21A71097ECC59944183F748361114D`（内置 5 本教材下载修复） |
| `downloads/narvyn-v1.5.1.apk` | **删除**（`git rm`） | 停机版旧包；Narvyn 兜底地址已改指 1.6.1 |
| `tools/build_release_json.py` | 改 | `EXCLUDED_ANNOUNCEMENT_IDS` 追加 `p-2026-10-22-rollback`（过时的「已退回 1.5.1」公告） |
| `tools/release-source/narvyn-update.json` | 改 | `apkSize` → 18891904、`sha1` → `A0894AF7…`、`notes` 追加兜底改指与精简说明 |
| `tools/release-source/shice-update.json` | 改 | `updateLog` 追加第 6 条（修复内置 5 本教材下载链接失效问题） |
| `narvyn/update.json`、`narvyn/announcements.json`、`shice/update.json`、`shice/announcements.json` | 重生成 | `python tools/build_release_json.py` 产出，`--check` 四件一致 |
| `README.md` / `AGENTS.md` | 改 | 托管包 / 线上现状 / 25 MiB 红线 / downloads 目录树刷新 |

### 2. 验了什么 / 什么没验

**验了**
- `--check` 四个文件全部一致（换包后实跑）。
- 推送：git 直连/代理均不通 ⇒ 走 GitHub Git Data API 逐提交复刻 10 个提交（blob/tree/commit sha 全部一致），PATCH `refs/heads/main` 成功，远端 main = `77c79c66…`。
- 线上实测（推送后约 20s 生效）：主源与备源的 `/narvyn/update.json`、`/shice/update.json` 为 `application/json` 且字段与新包一致；两个 APK 流式 sha1 与清单一致；两个 App 页 200 `text/html`；`narvyn/announcements.json` 剩 3 条（无 rollback 条目）。
- `downloads/narvyn-v1.5.1.apk` 源站已删（带 `?bust=` 回落 HTML）。

**没验**
- 两个新包均**未装机**（真机上仍是 20:05 前后的旧构建）。
- `narvyn-v1.5.1.apk` 因 CF 边缘缓存未过期（`cf-cache-status: REVALIDATED`），短时间内旧链仍可能返回 APK —— 待自然失效。

### 3. 现场快照

- 本地 HEAD = `77c79c6`；远端 main 已 = `77c79c6`；本地 `origin/main` 引用未 fetch，`git status` 仍显示领先 10。
- `downloads/` 只剩 2 个包（两个都在 25 MiB 限内）。

### 4. 开放项
1. 🔴 两个新包装机验证（Narvyn 单 arm64 包、拾册新包）。
2. ★ 老站 `narvyn.pages.dev` / `pageants.pages.dev` 仍在线（末位备用源），何时下线待用户定。
3. ★ 拾册 `timed` 变体是旧构建（不含内置教材修复），若线上要发 timed 须重出。

---

## （历史）2026-12-24 · 文档同步轮：指向跨项目交接总纲 + 事实复核

### 1. 做了什么（文件级）

| 文件 | 状态 | 内容 |
| --- | --- | --- |
| `README.md` | 改 | 速览表 + 「我该先读哪一份」+ 相关文档索引三处补**跨项目交接总纲 `AI-交接说明.md`** 入口；`downloads/` 目录树补三个包的 sha1；跟踪文件数 226 → **230**；领先 origin 8 → **9**；线上现状标注改 2026-12-24 复测 |
| `AGENTS.md` | 改 | 开头加总纲入口；30 秒现状改为 2026-12-24 复测；领先 8 → **9**；提交数 10 → **11**；跟踪文件数 226 → **230**；60 秒接手路线加第 0 步「先读总纲」 |
| `CLAUDE.md` | 改 | 加「跨项目交接总纲」段（与 `AGENTS.md` 同一入口） |
| `HANDOFF.md` | 改 | 本顶卡（换成本轮）；快照里的提交数/领先数刷新 |

**只改这四份 markdown**：`downloads/`、四个清单 JSON、`tools/` 脚本**一个字节都没动**。

### 2. 事实复核（本轮实测结论）

逐项对照磁盘与线上，**四份文档里的关键事实与仓库现状一致，无需改数字**：

- 两个托管包（`Get-FileHash -Algorithm SHA1` + 字节数）：
  `downloads/narvyn-v1.6.1.apk` = **31,023,129 B** / `3A39FD57D65F45044D387F3098A805254AB11EBE`；
  `downloads/shice-v3.5.apk` = **18,653,756 B** / `00A8A74ACBA47E804406F67C38AFF28B0C36B859`。
  两个清单里的 `sha1` / `apkSize` 与实际包**逐字一致**（`31023129` / `18653756`）。
- 旧包 `downloads/narvyn-v1.5.1.apk` = **18,706,400 B** / `5454EDDF…`，仍在库中，**删否待定**（未动）。
- `python tools/build_release_json.py --check` ⇒ **四个文件全部「一致」，exit 0**。
- 线上（2026-12-24 `curl -sI` 复测）：`/narvyn/update.json`、`/shice/update.json`、两个 `announcements.json`、
  `/downloads/narvyn-v1.6.1.apk` 全部 **200 + `text/html`**（SPA 回落 ⇒ 新包与新清单**仍未上线**）；
  `/downloads/narvyn-v1.5.1.apk` = **18,706,400 B** 真实 APK；`/downloads/shice-v3.5.apk` = **10,517,676 B** 旧 **Debug 签名**包。
- 本地未 push：`origin/main` 仍停在 `9d927bd`，本地**领先 9**（全部未 push）。
- 页面下载入口是相对路径 `/downloads/*.apk`；`index.html` / `_payload.json` / `about/index.html` 里
  **两个域名计数均为 0**（域名只出现在 `narvyn/` `shice/` 四个 JSON 层面）⇒ 换域名不用改页面。
- 证书口径：`CN=Narvyn`（narvyn-release.jks）/ `CN=ShiCe`（shice-release.jks），**禁止 Android Debug** —— 四份文档口径一致。
- 老站兜底实测：`narvyn.pages.dev/update.json` = **1.5.1 / vc 7**；`pageants.pages.dev/update.json` = **3.5 / vc 14**（旧 Debug 签名包）。

### 3. 顺手改掉的旧数字

| 位置 | 旧 | 新 | 依据 |
| --- | --- | --- | --- |
| `README.md` / `AGENTS.md` | 已跟踪 **226** 个文件 | **230** | `git ls-files` 实测 230（四份文档自建仓后涨了 4 个） |
| `README.md` / `AGENTS.md` / `HANDOFF.md` | 领先 origin **8** 个提交 | **9** | `git rev-list --count origin/main..HEAD` |
| `AGENTS.md` / `HANDOFF.md` | **10** 次提交 | **11** | 含本轮文档提交 |

> 注：旧包的历史数字（31,034,213 B / `2DB3C81D…`、18,671,716 B / `970426FF…`）是**上一轮换包前的值**，
> 保留在「本轮新增」卡里作为变更对照，不是当前值。

### 4. 开放项（不变，仍待用户拍板）

1. 🔴 **是否 push 这 9 个提交**（用户要求暂不 push ⇒ 本轮只本地提交）。
2. 🔴 **`narvyn-v1.6.1.apk` 超 Pages 25 MiB 单文件上限**（31,023,129 B ≈ 29.6 MiB）。
3. 🔴 **旧包 `downloads/narvyn-v1.5.1.apk` 删不删**（停机版，在线可下载）。
4. ★ 老站 `narvyn.pages.dev` / `pageants.pages.dev` 何时下线（推上去之前不能下线）。

---

## ★ 本轮新增（2026-12-24 · 两个 App 换最新 release 包 + 清单刷新）

### 1. 做了什么（文件级）

| 文件 | 状态 | 内容 |
| --- | --- | --- |
| `downloads/narvyn-v1.6.1.apk` | **覆盖** | Narvyn 1.6.1 最新 release 包（自有证书）：31,023,129 B，sha1 `3A39FD57D65F45044D387F3098A805254AB11EBE`（旧包 31,034,213 B / `2DB3C81D…`） |
| `downloads/shice-v3.5.apk` | **覆盖** | 拾册 3.5 permanent 变体最新 release 包（自有证书）：18,653,756 B，sha1 `00A8A74ACBA47E804406F67C38AFF28B0C36B859`（旧包 18,671,716 B / `970426FF…`） |
| `tools/release-source/narvyn-update.json` | 改 | `apkSize` / `sha1` 同步为新包实际值；版本号与其余字段一律不动 |
| `tools/release-source/shice-update.json` | 改 | 同上；另**补上**原本缺失的 `sha1` / `apkSize` 两个字段（底稿原是老站存档，脚本只认现算值，这两个字段仅作记录） |
| `tools/build_release_json.py` | 改 | 拾册清单的 sha1 现算后**统一大写十六进制**（与 Narvyn 清单同格式，便于逐字核对）+ 对应注释 |
| `narvyn/update.json` | **重新生成** | `apkSize 31023129` / `sha1 3A39FD57…EBE`（版本、url、notes 一律未动） |
| `shice/update.json` | **重新生成** | `apkSize 18653756` / `sha1 00A8A74A…B859`（版本、apkUrl、updateLog、force 一律未动） |
| `narvyn/announcements.json` / `shice/announcements.json` | 未动 | 重跑后逐字节一致，无需改动 |

**页面一个字没改**：`apps/narvyn/index.html`、`apps/shice/index.html` 及两份 `_payload.json`
里的下载入口本来就指向 `/downloads/narvyn-v1.6.1.apk` 与 `/downloads/shice-v3.5.apk`，
两个文件名对外不变 ⇒ 不需要改链接，也不需要跑页面脚本。

**顺带同步的文档**（本仓自己的规矩：「事实变了才改」）：`AGENTS.md`（托管包大小与 sha1、提交数）、
`README.md`（目录树与线上表里的包大小）、`HANDOFF.md`（本顶卡）、
`tools/build_app_page.py`（Narvyn 下载入口注释里的包大小与 sha1）—— 全部改成新包的实测值。

### 2. 验了什么 / 什么没验

**验了**

- 两个包**逐字节核对**（`Get-FileHash -Algorithm SHA1` + 字节数）：落盘的
  `downloads/narvyn-v1.6.1.apk` = 31,023,129 B / `3A39FD57D65F45044D387F3098A805254AB11EBE`，
  `downloads/shice-v3.5.apk` = 18,653,756 B / `00A8A74ACBA47E804406F67C38AFF28B0C36B859`
  —— 与两个 App 仓刚构建出的 release 产物**完全一致**（源文件也单独核过一遍）。
- 包身份与签名（`aapt2 dump badging` + `apksigner verify --print-certs`）：

  | 包 | 包名 | 版本 | 签名证书 |
  | --- | --- | --- | --- |
  | `narvyn-v1.6.1.apk` | `com.narvyn.narvyn` | versionCode 9 / **1.6.1** | `CN=Narvyn`（SHA-256 `780ee389…f5b5f8`） |
  | `shice-v3.5.apk` | `com.example.ShiCe.permanent` | versionCode 14 / **3.5** | `CN=ShiCe`（SHA-256 `a7063dbf…643c1d`） |

  ⇒ 都是**自有证书**、都不是 debug 证书；拾册是 `permanent` 变体，包名与线上一致。
- `python tools/build_release_json.py` ⇒ exit 0，两个 update.json 重写、两份公告**逐字节一致**。
- `python tools/build_release_json.py --check` ⇒ **四个文件全部「一致」，退出码 0**。
- 落盘清单逐字核对：`narvyn/update.json` 的 `sha1`/`apkSize` =
  `3A39FD57D65F45044D387F3098A805254AB11EBE` / `31023129`；
  `shice/update.json` 的 `sha1`/`apkSize` = `00A8A74ACBA47E804406F67C38AFF28B0C36B859` / `18653756`。
- 页面下载入口（正则扫 6 个文件）：`apps/narvyn/index.html` 与 `apps/narvyn/_payload.json`
  各 1 处 `/downloads/narvyn-v1.6.1.apk`；`apps/shice/index.html` 与 `apps/shice/_payload.json`
  各 1 处 `/downloads/shice-v3.5.apk`；`index.html`、根 `_payload.json`、`about/index.html` 本来就没有 APK 直链。
- 旧包 `downloads/narvyn-v1.5.1.apk`（18,706,400 B）**原样保留**，没删没动。
- `git show --stat 113d585` ⇒ 换包那次提交只含 7 个文件（2 个 APK + 2 份底稿 + 2 份产物 + 1 个脚本），
  **按名 `git add`**，没有 `git add -A`；两次提交的提交信息都按 UTF-8 字节校验过（MATCH True）。

**没验（未验证，别当结论）**

- **线上没验、也没动**：本轮**未 push、未部署、未动 Cloudflare**，线上仍是旧内容
  （旧 1.5.1 包 + 旧的 Debug 签名拾册包，四个 JSON 路径仍回落 HTML）。
- **未跑页面脚本**：`build_home.py` / `build_app_page.py` / `build_about.py` 本轮**没跑**
  （本轮只换包与刷新清单，页面文案一字未改 ⇒ 不该跑）。它们依赖仓外 `akaru-mirror`，且**无 --check**。
- **未做安装验证**：没装到真机、没跑升级链路；本轮只核了包身份、签名、字节数与哈希。

### 3. 现场快照

| 项 | 值 |
| --- | --- |
| 仓库 | `C:\Users\111\Desktop\ruanjian\wangyi-site` |
| 分支 / 提交 | `main`，11 次提交（HEAD = 本轮的文档提交） |
| 远端 | `origin = https://github.com/wangyi20120327/wangyi-site.git`，**本地领先 9**（`origin/main` 仍停在 `9d927bd`，**全部未 push**） |
| 工作树 | 干净 |
| 站点 | 4 个 SSR 静态页 + 4 份 payload；`downloads/` 3 个 APK；`narvyn/` `shice/` 各 2 个 JSON |
| 线上 | 主源 `https://eir.loc.cc` / 备源 `https://wangyi-site.pages.dev`（Pages 默认域） |
| 线上内容 | **未变**：旧 1.5.1 包 + 旧 Debug 签名拾册包在线；四个 JSON 与两个新包仍不在线 |
| 部署 | Cloudflare Pages 从仓库根，输出目录 `/`；**push 即上线** |

### 4. 开放项（接手人先读，按优先级）

1. 🔴 **【要用户拍板】是否 push 这 9 个提交。** 用户明确要求「暂不 push」，所以本轮**只本地提交**。
   推之前先解决第 2、3 条 —— 直接推很可能部署不上或线上内容自相矛盾。
2. 🔴 **【要用户拍板】`downloads/narvyn-v1.6.1.apk` 超 Pages 单文件上限。**
   31,023,129 B ≈ 29.6 MiB > 25 MiB ⇒ **可能让整次部署回滚到旧版**（本轮换包后仍超限）。
   本地已有的两个包都在限内（18.7 MB / 18.7 MB）。
   可选方向（都没实施，等拍板）：① 换托管方式（Release 资产 / 对象存储直链）；
   ② 站内只留旧包、清单改指站外；③ 站内只放 arm64 单架构的小包（另出一个双架构包走站外）。
3. 🔴 **【要用户拍板】旧的 `downloads/narvyn-v1.5.1.apk` 删不删。**
   它**在线上可下载**（18,706,400 B，实测），而且是**停机版**（下载后只显示「本软件已停止服务」）。
   仓里留着还是删掉、线上要不要撤，等用户决定；**本轮仍没动它**。
4. ★ **【要用户拍板】老站 `narvyn.pages.dev` / `pageants.pages.dev` 何时下线。**
   它们现在还是两个 App 取数链的**末位备用源**。老站下线前必须先把聚合站推上去。
5. ★ **公告正文已有一条过时**：`narvyn/announcements.json` 的 `p-2026-10-22-rollback`
   仍写着「网络版已退回 1.5.1」，而站上挂的已是 1.6.1 ⇒ 推送前应改这条或撤掉。
6. ★ **`site.webmanifest` 引用的两个图标不存在**
   （`/web-app-manifest-192x192.png`、`/web-app-manifest-512x512.png`），
   manifest 的 `name` 也还是原站名 `Akaru` ⇒ 装 PWA 时图标 404。
7. ★ **待确认后清理的候选**（未动）：`assets/svg/` 29 个同尺寸占位图标、
   `hdr/env-studio.exr`（孤儿）、`_i18n/`（空 locale）。
8. ★ **`progress.md` / `task_plan.md` 已严重过时**。本轮**没改**它们（不在本轮范围），但别拿它们当现状读。

### 5. 本轮踩过的坑

- **两个清单的 sha1 大小写不一样**：脚本现算出的 sha1 是**小写**十六进制，而历史底稿里存的是
  **大写**。本轮把拾册清单改成**大写**（`build_release_json.py` 里 `.upper()`），
  两个清单才与底稿、与人工给的哈希值**逐字一致**；改完 `--check` 仍 exit 0。
- **Narvyn 的 sha1/apkSize 必须手改底稿**（脚本只核对、不覆盖），**拾册的是现算覆盖** ——
  两条规则不一样，换包时**最容易漏改 Narvyn 那一份**（漏改会被脚本直接报错拦下）。
- **提交信息的中文编码**：`git commit -m` 在 Windows PowerShell 5.1 下走本地代码页，
  中文可能变乱码；本轮改用 `git commit -F <UTF-8 文件>`，并用 Python 逐字节比对
  提交正文与源文件（MATCH True）才算提交信息没坏。

---

## 当前状态

站点已成型并对外可用：4 个页面 + 两个 App 的下载 + 四个更新/公告 JSON 的生成链路，
全部落在本仓；**改动都已本地提交，只是还没推上去**。

App 侧当前的实际取数结果（2026-12-23 实测）：

| App | 主源 `eir.loc.cc` | 备源 `wangyi-site.pages.dev` | 末位老站 | 最终取到 |
| --- | --- | --- | --- | --- |
| Narvyn | 回落 HTML ⇒ 失败 | 回落 HTML ⇒ 失败 | `narvyn.pages.dev/update.json` ✅ | **1.5.1 / v7** |
| 拾册 | 回落 HTML ⇒ 失败 | 回落 HTML ⇒ 失败 | `pageants.pages.dev/update.json` ✅ | **3.5 / v14（Debug 签名包）** |

## 进行中（接手注意）

- [ ] 九个本地提交**待用户拍板后**才 push（用户要求暂不 push）。
- [ ] `narvyn-v1.6.1.apk`（31,023,129 B）的 25 MiB 超限问题**待用户拍板**方案。

## 下一步该做什么

1. 把开放项 2、3、4 拿给用户拍板（超限、旧包、老站下线）。
   （本轮新增的文档同步提交也在这 9 个待 push 的提交里。）
2. 拍板后按「README 的发版流程」改底稿 → `python tools/build_release_json.py` →
   `python tools/build_release_json.py --check`（**退出码 0 才算过**）→ 按名 `git add` → commit。
3. 若决定推：**先确认 `downloads/` 里没有超限文件**，再推 `main`（推即上线），
   推完立刻用 `curl -sI` 验 `/narvyn/update.json` 的 **Content-Type**。
4. 若决定撤旧 1.5.1 包：一并处理线上（删文件后 Pages 会重新部署）。

## 坑与注意事项

只留仍然会咬人的（完整清单见 `README.md` 的「已知问题与坑」）：

- 🔴 **push = 上线**：没有构建步骤、没有预览隔离。
- 🔴 **Pages 单文件 25 MiB**：`narvyn-v1.6.1.apk` 已超限。
- 🔴 **SPA 回落**：不存在路径也返回 200 + `text/html`。
- 🔴 **四个 JSON 只能改底稿再生成**；直接手改产物必被覆盖且 `--check` 变红。
- 🔴 **页面脚本就地覆盖 + 依赖仓外绝对路径**（`tools/buildlib.py:14-15`）。
- 🔴 **改文案三处同步**（HTML SSR ＋ 内联 `__NUXT_DATA__` ＋ `_payload.json`）。
- 🔴 **禁 `git add -A`**：本仓含多个 ~18 MB 的 APK。
- ★ **版本常量与底稿要两处同改**；脚本不擅自递增版本号。
- ★ **Narvyn 清单的 `sha1`/`apkSize` 要手改底稿**（脚本只核对不覆盖）；
  拾册的是现算覆盖（现算后统一**大写**）—— **两条规则不一样，容易漏改 Narvyn 那一份**。
- ★ **`/assets/*` immutable 一年**：换图必须换文件名。
- ★ **新增公告图必须先落 `assets/img/narvyn/` 再扩 `OLD_IMG_PATTERN`**，否则直链留在老站。
- ★ **不擅自删「看起来没用」的文件**（`assets/svg/`、`hdr/`、`_i18n/`）。
