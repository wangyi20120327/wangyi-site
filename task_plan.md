# task_plan.md —— 王祎软件聚合官网

## 目标

把 `akaru-mirror` 当模板，改造成软件聚合官网：**首页 + Narvyn + 拾册(ShiCe) + 关于我**。
动画不动、布局不动，只改内容层与配色。纯静态，最终托管到 Cloudflare Pages。

## 步骤与状态

| # | 步骤 | 状态 |
| --- | --- | --- |
| 0 | 召唤 Skill（universal-dev-rules → design-review 系列 → 浏览器取证） | 进行中 |
| 1 | 摸清改造机制（确认 chunk 是否要改） | ✅ 完成，结论见 `findings.md` §1 |
| 2 | 骨架搭建（拷 `_nuxt`/字体/GLB/HDR/SVG） | ✅ 完成，4.0 MB / 152 文件 |
| 3 | 素材准备（转 WebP、拷 APK、宣传片裁剪） | 待办 |
| 4 | 内容重写（HTML + 内联 `__NUXT_DATA__` + `_payload.json` 三处同步） | 待办 |
| 5 | 换肤（页面级 CSS 变量覆盖）+ 清外网残留 + 路由改名 | 待办 |
| 6 | 验证：先桌面，后手机 | 待办 |

## 关键路径

- 新站：`C:\Users\111\Desktop\ruanjian\wangyi-site`
- 模板源：`C:\Users\111\Desktop\ruanjian\akaru-mirror\site`（原样保留，即备份）

## 不做的事

- 不改动画 chunk、CSS 动画规则、DOM 结构（只改文本节点与资源属性）
- 不做 Thalyn（用户决定）
- 不建 GitHub 仓库、不申请域名（用户说先把代码弄好）
- 不参考任何外部网站的设计
- 不编造个人信息，不确定的留占位

## 待用户拍板

- **Narvyn 停机门禁**：`Narvyn/narvyn/lib/shutdown.dart:16` 写死 2026-12-20 12:00 起只显示「本软件已停止服务」；官网与 App 内多处写「个人自用 · 请勿公开分发」。上公开官网与这两条冲突。
