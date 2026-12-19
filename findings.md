# findings.md —— 已核事实（每条带出处）

## 1. 改造机制：动画 chunk 一个字都不用改 🔴 最关键

**已证**。图片与视频 URL 全部由 **payload 数据**在运行时拼出，builder 在入口 chunk 里，参数来自 payload：

| 资源 | builder 位置 | 拼 URL 的依据 | 改法 |
| --- | --- | --- | --- |
| 图片 | `site/_nuxt/C73z-ODR.js:7` 的 `Z8()` | `asset.id` + `asset.width` + `asset.height` + `asset.format` → `{baseUrl}/images/{projectId}/{dataset}/{id}-{w}x{h}.{format}` | 改 payload 里的 ref 字符串 `image-{id}-{w}x{h}-{format}`，并建同名文件 |
| 视频 | `C73z-ODR.js:216` | `asset.playbackId` + `static_renditions.files[].name`（按 bitrate 降序取 `[0]`）→ `/stream.mux.com/{playbackId}/{name}` | 改 payload 的 `playbackId` 与 `files[].name`，并建同名文件 |
| 视频封面 | `C73z-ODR.js:216` | `/image.mux.com/{playbackId}/thumbnail.jpg?time=0` | 改 `playbackId` 并建同名文件 |

`baseUrl` 默认 `/cdn.sanity.io`，`projectId`/`dataset` 来自 Sanity client 配置（现值 `zvxprgaj` / `production`）。

**推论**：新站保留 `cdn.sanity.io/images/zvxprgaj/production/` 这套**纯静态目录结构**，只把文件名换成自己的，builder 原样工作，hydration 不会把图片路径改回去。

## 2. 内容双写：HTML 与 payload 必须一致

**已证**。
- 内容是 SSR 静态写死在 HTML 里（`site/index.html` 有完整 `HomeHero` / `HomeFeaturedProjects` DOM）。
- 同一份数据还以两种形式存在：HTML 内联 `<script id="__NUXT_DATA__">`（7,627 字符）+ `site/_payload.json`（64 KB）。
- payload 是 **devalue 扁平数组**（1,575 节点，其中 609 个字符串），父节点用索引引用子节点，**字符串是叶子节点，替换不破坏索引**。
- `AppImage` 组件带 `data-nuxt-img` + 9 变体 srcset，hydration 时会用 payload 重建 → 只改 HTML 会被覆盖。

**推论**：改造脚本必须对「HTML SSR 文本节点 + HTML 内联 `__NUXT_DATA__` + `_payload.json`」三处用同一份映射。

## 3. 视频懒加载是源站行为，不是缺陷

**已证**。`static_renditions.status === "ready"`、`files` 里有 `high.mp4`(1280×720) / `medium.mp4` / `low.mp4`，builder 条件满足；但 `appendVideo()` 只在组件激活时调用（`C73z-ODR.js:216` 的 `s.value` 标志），所以静态下 `video.src` 为空。与 `akaru-mirror/findings.md` §4 的双 tab 对照结论一致。

## 4. 路由表在入口 chunk

**已证**。`site/_nuxt/C73z-ODR.js:3` 含 `path:"/projets/"` 与 `path:"/projets/:uid()/"`（动态路由，一个路由覆盖全部项目页）。改路径名只需替换这两处字符串，并同步 HTML 与 payload 里的链接。

## 5. 配色集中在主样式

**已证**。`site/_nuxt/entry.DK-L-4Hl.css`（88 KB）定义 29 个变量：`--primary #fff`、`--secondary #0e0e0e`、`--highlight #7345ff`、调色板 `--terra #e49366` / `--purple #7345ff` / `--beige #f1efeb` / `--green` / `--pink` / `--blue` 等。多个组件 CSS 用 `--color: var(--terra)`。

**推论**：页面 `<head>` 追加 `<style>:root{...}</style>` 即可按页换肤，不动 `entry.css`（也避免违反「静态资源不同名覆盖」红线）。

## 6. 动画钩子清单（改内容不能删）

**已证**。`PageLoader`、`PageTransition`、`ScrollBar-component`/`-thumb`、`TheHeader`、`TheNavigation`/`TheNavigationBurger`、`HomeLetters`/`Letters`（SVG 字母动画，5 个 `<svg>`）、`SplitText`/`AnimatedSplitText`、`AppImage --lazy`、`VideoLoop`。

## 7. 素材与工具链

**已证**。
- Narvyn：6 张 720×1280 **已是 WebP** 截图 + `logo-v6-{16,32,48,56,180,192,512}.png` + `favicon-v6.ico` + 1024 母版；文案在 `Narvyn/website/index.html`（「看到就下，下完就玩」）。
- 拾册：7 张 1080×2208 JPG（`Pageant/shots/*-20261205.jpg`）+ 4 张桌面 WebP + 20 张 captures PNG + 512 图标 + 74 秒 1080p 宣传片；文案在 `Pageant/index.html`（「把整本教材，装进口袋。」）。
- 工具：`python 3.11.9 + PIL 12.3.0` ✅、`ffmpeg 9.0.1` ✅；`cwebp` / ImageMagick / `sharp` **均不可用** → 转 WebP 只能走 PIL 或 ffmpeg。

## 8. 两个 App 的配色实际差异

**已证**。主色撞色（都是 `#2458D8`），差异在底色体系：
- Narvyn：白底 `#FFFFFF` + 亮蓝，深色 `#000000`/`#0E0F12`；官网自用 `#3D6BE5`/`#5EA2FF`。
- 拾册：墨玻璃——深底 `#191919`、浅底 `#F2F3F5`，主文字 `#F5F6F8`/`#111318`；宣传片另有档案风纸色 `#F2F1EC` / 墨 `#16161A`。

## 9. 待证

| 事项 | 需要什么才能证 |
| --- | --- |
| 页面运行时是否真的不发 `/api.sanity.io` 请求 | 浏览器 Network 面板实测 |
| `HomeLetters`（SVG 字母动画）换成文字后动画是否仍触发 | 改完实测滚动/加载动画 |
| 拾册教材总数（3321 / 3326 / 3565 三处冲突） | 用户核定，官网暂不写数字 |
