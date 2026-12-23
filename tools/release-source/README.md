# 底稿目录（release-source）

这是 `tools/build_release_json.py` 的**输入底稿**。脚本从这里拉四份底稿 → 改写下载地址 /
图片直链 → 按排除清单剔除指定公告 → 生成仓库里的四个产物：

| 底稿文件 | 生成产物 |
| --- | --- |
| `narvyn-update.json` | `narvyn/update.json` |
| `narvyn-announcements.json` | `narvyn/announcements.json` |
| `shice-update.json` | `shice/update.json` |
| `shice-announcements.json` | `shice/announcements.json` |

## 为什么底稿要随仓入库

老站 `narvyn.pages.dev` / `pageants.pages.dev` 还在线，但停在 **1.5.1 / versionCode 7**；
聚合站要托管的 Narvyn 已经是 **1.6.1 / versionCode 9**，老站拿不到这份清单。
底稿随仓入库以后：

* 脚本**默认离线**跑这四份底稿，`--check` 不依赖外网，随时可复核；
* 老站下线后照样能重跑生成；
* 底稿与产物在同一个 commit 里，差异一眼能看出。

## 各文件的来历

* `narvyn-update.json`：**聚合站自己的 1.6.1 发布清单**（2026-12-23 定版）。
  文案取自 App 源码仓 `website/update.json` 里同一版的发布说明（作者本人写的）；
  `apkSize` / `sha1` 按本次实际出包的双架构包（arm64-v8a + x86_64）填写，
  脚本每次重跑都会拿 `downloads/` 里的 APK 逐字节复核。
* `narvyn-announcements.json`：老站公告底稿原样存档（**含** `p-2026-10-07-clock`
  那条弹窗公告 —— 它由脚本的排除清单剔除，所以底稿里保留，产物里没有）。
* `shice-update.json` / `shice-announcements.json`：老站拾册底稿原样存档。

## 怎么刷新底稿

老站发布了新公告时，把老站的四个文件重新下载到本目录并按上表改名：

```powershell
Invoke-WebRequest https://narvyn.pages.dev/update.json         -OutFile narvyn-update.json
Invoke-WebRequest https://narvyn.pages.dev/announcements.json  -OutFile narvyn-announcements.json
Invoke-WebRequest https://pageants.pages.dev/update.json        -OutFile shice-update.json
Invoke-WebRequest https://pageants.pages.dev/announcements.json -OutFile shice-announcements.json
```

也可以直接让脚本联网拉（忽略本目录）：

```powershell
python tools/build_release_json.py --online
```

## 校验

```powershell
python tools/build_release_json.py --check   # 只比对不写盘，四个文件都一致则 exit 0
```
