# progress.md —— 时间线（最新在顶部）

## 2026-12-08 · 搭骨架 + 摸清改造机制

- 建 `C:\Users\111\Desktop\ruanjian\wangyi-site`，从镜像拷骨架：`_nuxt`(115) + `_i18n` + `assets/svg` + `hdr` + favicon 系列 = **4.0 MB / 152 文件**。原站 805 张图与 14 个视频**不带**。
- 确认改造机制（详见 `findings.md` §1）：图片/视频 URL 由 payload 数据拼出，**动画 chunk 不用改**。新站沿用 `cdn.sanity.io/images/zvxprgaj/production/` 纯静态目录结构，只换文件名。
- 确认内容必须三处同步：HTML SSR 文本 + HTML 内联 `__NUXT_DATA__` + `_payload.json`。
- 召唤 `universal-dev-rules`。
- **待用户拍板**：Narvyn 停机门禁（2026-12-20 12:00）与「请勿公开分发」标注。

## 下一步

1. 素材准备：拾册截图/图标转 WebP（PIL），拷 APK，宣传片裁剪。
2. 内容重写：首页 + Narvyn + 拾册 + 关于我。
3. 换肤与清理外网残留、路由改名 `/projets/` → `/apps/`。
4. 验证：先桌面，后手机。
