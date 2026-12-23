# 交接看板 —— 聚合站（wangyi-site）

> 本文件只反映「现在」。每次收工**覆盖式**重写，不保留历史 —— 历史过程看 `git log` 与
> `findings.md`。卡里只写接手人**自己翻不出**的东西：意图、决策状态、现场快照、踩过的坑。
> 工程事实带出处、链接 docs，不复述。

**最后更新：** 2026-12-23 21:40 · by MCode（MiniMax Code）
**项目阶段：** 站点与两份清单/公告机制**都已落地并本地提交**；**本轮只做文档新建与线上实测**，
代码、产物、脚本参数**全部未动**，**未 push、未部署、未动 Cloudflare**。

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

## ★ 本轮新增（2026-12-23 · 文档新建轮 + 线上实测）

### 1. 做了什么（文件级）

| 文件 | 状态 | 内容 |
| --- | --- | --- |
| `README.md` | **新建** | 站点是什么、技术栈与分层、目录结构、页面与清单的生成方式、`--check` 的准确语义、域名接入要点、线上现状表、发版流程、20 条已知坑、文档索引 |
| `AGENTS.md` | **新建** | 30 秒现状表、长期约定、60 秒接手路线、16 条绝对红线、常用命令、交接协议、写作格式、文件地图、禁忌 |
| `CLAUDE.md` | **新建** | 指向 `AGENTS.md` 的指针 + 长期约定摘要 + 两条硬要求 |
| `HANDOFF.md` | **新建** | 本文件 |

**代码、产物、脚本参数一个字节都没动。** 本地 `main` 领先 `origin/main` 仍为 **5 个提交**。

### 2. 验了什么 / 什么没验

**验了（只读实测）**

- `git rev-list --left-right --count HEAD...origin/main` = **ahead 5 / behind 0**
  ⇒ 四个 JSON、`narvyn-v1.6.1.apk`、新的 `shice-v3.5.apk` **只在本地**。
- 线上逐个 HTTP 头实测（2026-12-23 21:3x）：

  | URL | 实际 |
  | --- | --- |
  | `GET https://eir.loc.cc/narvyn/update.json` | **200 + `text/html`**（首页 HTML，不是 JSON） |
  | `GET https://wangyi-site.pages.dev/narvyn/update.json` | **200 + `text/html`**（同上） |
  | `GET https://eir.loc.cc/shice/update.json` | **200 + `text/html`**（同上） |
  | `HEAD https://eir.loc.cc/downloads/narvyn-v1.5.1.apk` | 200 + `application/vnd.android.package-archive` + **Content-Length 18706400** |
  | `HEAD https://eir.loc.cc/downloads/shice-v3.5.apk` | 200 + APK + **Content-Length 10517676** |
  | `HEAD https://eir.loc.cc/downloads/narvyn-v1.6.1.apk` | 200 + **`text/html`**（回落，新包不在线） |
  | `GET https://narvyn.pages.dev/update.json` | 真 JSON：**1.5.1 / versionCode 7**，`apkSize 18706400`，`sha1 5454eddf…` |
  | `GET https://pageants.pages.dev/update.json` | 真 JSON：**3.5 / versionCode 14**，`apkUrl` 指向老站 Debug 签名包 |

- 仓内 `downloads/` 三个 APK 的 SHA-1 与磁盘一致：
  `narvyn-v1.5.1.apk` = `5454EDDF221FF86D6854F6A5092A00F6D6854708`（18,706,400 B）、
  `narvyn-v1.6.1.apk` = `2DB3C81D236E00120E7A796A6578D02EF397A077`（31,034,213 B）、
  `shice-v3.5.apk` = `970426FF781299FA1B7B9444D0F579818D1B5095`（18,671,716 B）。
- `tools/build_release_json.py` 的 `--check` 语义按源码逐行读出（`main()` 第 342–399 行）：
  一致 → `[一致]` + **exit 0**；不一致 → `[不一致]` + **exit 1**；中途硬失败（底稿缺失 /
  非合法 JSON / 版本常量与底稿不符 / APK 的 sha1·apkSize 对不上）也 **exit 1**。
  ⚠ **`--check` 比对的是「仓库内产物文件」，不是线上 HTTP 状态**（脚本 help 文本措辞易误解）。
- 页面生成关系按写盘点确认：`build_home.py:1255/414` → `index.html` + `_payload.json`；
  `build_app_page.py:590/360` → `apps/narvyn|shice/index.html` + payload；
  `build_about.py:583/296` → `about/index.html` + payload。三个都**无 `--check`、无备份、就地覆盖**。

**没验（未验证，别当结论）**

- **未跑任何生成脚本**（本轮只读 + 写文档）⇒ 四个 JSON 的「字节级可重现性」未实测。
- **未核 Cloudflare 后台**：`eir.loc.cc` 与本 Pages 项目的绑定关系、项目名、源仓库绑定、
  生产分支、框架预设「无」、构建命令「空」、输出目录 `/` —— 仓库内**无任何配置可佐证**
  （无 `wrangler.toml` / `package.json` / `.github/` / `_headers` / `_redirects` / `CNAME`）。
  这些属**部署后台设置**，需在 Cloudflare 控制台确认。
- `assets/svg/` 29 个同尺寸图标是否被引用、
  `hdr/env-studio.exr` 运行时是否仍被加载 —— **均未确认**。
- `akaru-mirror` 镜像源当前是否仍与仓内产物同源、页面脚本能否原样重跑 —— **未确认**
  （本轮没跑过）。

### 3. 现场快照

| 项 | 值 |
| --- | --- |
| 仓库 | `C:\Users\111\Desktop\ruanjian\wangyi-site` |
| 分支 / 提交 | `main`，7 次提交（HEAD `837db7a`） |
| 远端 | `origin = https://github.com/wangyi20120327/wangyi-site.git`，**本地领先 5**（`fd054d0` `372d4df` `6d9ca89` `9973f47` `837db7a`） |
| 工作树 | 干净（本轮只新增 4 份 md，尚未提交） |
| 站点 | 4 个 SSR 静态页 + 4 份 payload；`downloads/` 3 个 APK；`narvyn/` `shice/` 各 2 个 JSON |
| 线上 | 主源 `https://eir.loc.cc` / 备源 `https://wangyi-site.pages.dev`（Pages 默认域） |
| 线上内容 | **旧的 1.5.1 包 + 旧的 Debug 签名拾册包在线；四个 JSON 与 1.6.1 新包不在线** |
| 部署 | Cloudflare Pages 从仓库根，输出目录 `/`；**push 即上线** |

### 4. 开放项（接手人先读，按优先级）

1. 🔴 **【要用户拍板】是否 push 这 5 个提交。** 用户明确要求「暂不 push」，所以本轮**只本地提交**。
   推之前先解决第 2、3 条 —— 直接推很可能部署不上或线上内容自相矛盾。
2. 🔴 **【要用户拍板】`downloads/narvyn-v1.6.1.apk` 超 Pages 单文件上限。**
   31,034,213 B ≈ 29.6 MiB > 25 MiB ⇒ **可能让整次部署回滚到旧版**。
   本地已有的两个包都在限内（18.7 MB / 18.7 MB）。
   可选方向（都没实施，等拍板）：① 换托管方式（Release 资产 / 对象存储直链）；
   ② 站内只留旧包、清单改指站外；③ 站内只放 arm64 单架构的小包（另出一个双架构包走站外）。
3. 🔴 **【要用户拍板】旧的 `downloads/narvyn-v1.5.1.apk` 删不删。**
   它**在线上可下载**（18,706,400 B，实测），而且是**停机版**：
   该包的 SHA-1 `5454eddf…` 与老站 2026-10-21 发布的清单一致 ⇒ 它内置的是
   **2026-12-20 12:00** 的门禁（当年 12-11 才把门禁延期到 2027-12-20，**改的是源码，没重发包**）
   ⇒ **今天下载它，打开只会看到「本软件已停止服务」**。
   仓里留着还是删掉、线上要不要撤，等用户决定；**本轮没动它**。
4. ★ **【要用户拍板】老站 `narvyn.pages.dev` / `pageants.pages.dev` 何时下线。**
   它们现在还是两个 App 取数链的**末位备用源**（App 实测最终落到它们，仍是 1.5.1 / 旧 Debug 包）。
   老站下线前必须先把聚合站推上去，否则 App 会全源失败。
5. ★ **公告正文已有一条过时**：`narvyn/announcements.json` 的 `p-2026-10-22-rollback`
   仍写着「网络版已退回 1.5.1」，而站上挂的已是 1.6.1 ⇒ 推送前应改这条或撤掉。
6. ★ **`site.webmanifest` 引用的两个图标不存在**
   （`/web-app-manifest-192x192.png`、`/web-app-manifest-512x512.png`），
   manifest 的 `name` 也还是原站名 `Akaru` ⇒ 装 PWA 时图标 404。
7. ★ **待确认后清理的候选**（未动）：`assets/svg/` 29 个同尺寸占位图标、
   `hdr/env-studio.exr`（孤儿）、`_i18n/`（空 locale）。
8. ★ **`progress.md` / `task_plan.md` 已严重过时**（仍写「步骤 3/4/5/6 待办」「不建 GitHub 仓库」、
   「不申请域名」）。本轮**没改**它们（不在本轮范围），但别拿它们当现状读。

### 5. 本轮踩过的坑

- **SPA 回落把「404」伪装成「200」**：本轮一开始差点把线上 `/narvyn/update.json` 的 200 当成
  「清单已上线」—— 看 Content-Type 才发现是首页 HTML。**判断资源在不在必须看 Content-Type。**
- **`--check` 的「现网文件」是仓库内产物，不是线上**：脚本 help 文本这么写容易误读成线上校验。
  真正验线上要另外发 HTTP 请求。
- **「线上还是旧的 1.5.1」这句话有两层**：① 聚合站上旧的 1.5.1 APK 还在；② App 实际取到的
  1.5.1 清单来自**老站** `narvyn.pages.dev`（因为聚合站的清单路径回落成了 HTML）。
  写文档时别混成一句。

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

- [ ] 五个本地提交**待用户拍板后**才 push（用户要求暂不 push）。
- [ ] `narvyn-v1.6.1.apk` 的 25 MiB 超限问题**待用户拍板**方案。

## 下一步该做什么

1. 把开放项 2、3、4 拿给用户拍板（超限、旧包、老站下线）。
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
  拾册的是现算覆盖 —— **两条规则不一样，容易漏改 Narvyn 那一份**。
- ★ **`/assets/*` immutable 一年**：换图必须换文件名。
- ★ **新增公告图必须先落 `assets/img/narvyn/` 再扩 `OLD_IMG_PATTERN`**，否则直链留在老站。
- ★ **不擅自删「看起来没用」的文件**（`assets/svg/`、`hdr/`、`_i18n/`）。
