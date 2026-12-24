# CLAUDE.md

Claude 系工具：直接读同目录 **AGENTS.md** 并照它执行——那里是本仓唯一的 AI 入口
（30 秒现状、红线、常用命令、交接协议都在）；接手界面看 **HANDOFF.md** 顶卡，
想搞懂站点本身看 **README.md**。

本文件刻意**不维护任何重复内容**。校验你看对了地方的一句话：
聚合站 = Cloudflare Pages 静态站（仓库根即发布根），托管 Narvyn 与拾册两个 App 的
**官网 + 下载页 + 更新清单 + 公告**；详情在 `README.md`。

**跨项目交接总纲：** 本项目的跨项目交接总纲见 ruanjian 根目录的 `AI-交接说明.md`
（Narvyn / 拾册 / 聚合站三个项目的版本、包、证书、托管链路、未完成事项都在那儿）。

## ★ 长期约定（用户已拍板，别推翻）

- **所有发布包统一用咱们自己的证书签名，禁止再用 Android Debug 证书签名。**
  Narvyn 用 `narvyn-release.jks`（`CN=Narvyn`），拾册用自有 `shice-release.jks`（`CN=ShiCe`）。
  换证书 = 换应用身份 ⇒ 老用户必须卸载重装、应用数据清空。
  细则见 `AGENTS.md` 的「长期约定」与 `README.md` 的「已知问题与坑」。
- **更新清单与公告托管在聚合站** `https://eir.loc.cc`（**主源**）/ `https://wangyi-site.pages.dev`（**备用源**）——
  **主源在前、备用源在后**；**公告与更新清单独立成源**；两个 App 都有可编辑的「更新源」；
  **App 内置兜底公告已删除**。本站的职责就是把这四份 JSON 按上面的顺序摆对。
  机制与脚本用法见 `README.md` 与 `tools/release-source/README.md`。
- **用户明确要求暂不 push、不部署、不动 Cloudflare。** 本地提交即可。

**两条硬要求：**

1. **开工前**读 `HANDOFF.md`（项目现在到哪了）+ `AGENTS.md` 的「绝对红线」
2. **收工前**必须更新 `HANDOFF.md`（顶卡加一张）

没更新交接文档 = 这次工作不算完成。
