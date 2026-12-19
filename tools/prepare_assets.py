# -*- coding: utf-8 -*-
"""素材准备：把两个 App 的截图/图标转成 WebP，落到 builder 会命中的目录。

builder 规则（见 findings.md §1）：
  payload ref = image-{id}-{w}x{h}-{format}
  -> URL = /cdn.sanity.io/images/zvxprgaj/production/{id}-{w}x{h}.{format}
所以落盘文件名必须是 {id}-{w}x{h}.webp
"""
import os
import glob
from PIL import Image

DST = r"C:\Users\111\Desktop\ruanjian\wangyi-site\cdn.sanity.io\images\zvxprgaj\production"
os.makedirs(DST, exist_ok=True)

NARVYN_IMG = r"C:\Users\111\Desktop\ruanjian\Narvyn\website\assets\img"
NARVYN_ICON = r"C:\Users\111\Desktop\ruanjian\Narvyn\docs\design\app-icon\app-icon-master-1024.png"
SHICE_SHOTS = r"C:\Users\111\Desktop\ruanjian\Pageant\shots"
SHICE_ICON = r"C:\Users\111\Desktop\ruanjian\ShiCe\app\src\main\res\drawable-nodpi\app_icon_source.png"

QUALITY = 86
done = []


def save(im, name_id):
    w, h = im.size
    fn = f"{name_id}-{w}x{h}.webp"
    path = os.path.join(DST, fn)
    im.convert("RGB").save(path, "WEBP", quality=QUALITY, method=6)
    done.append((fn, os.path.getsize(path)))


# --- Narvyn：截图已是 WebP，重新编码统一质量 ---
for f in sorted(glob.glob(os.path.join(NARVYN_IMG, "shot-*.webp"))):
    key = os.path.basename(f).replace(".webp", "").replace("shot-", "")
    save(Image.open(f), f"narvyn-shot-{key}")

# --- Narvyn：logo / 图标 ---
save(Image.open(os.path.join(NARVYN_IMG, "logo-v6-512.png")), "narvyn-logo")
save(Image.open(NARVYN_ICON).resize((512, 512), Image.LANCZOS), "narvyn-icon")

# --- 拾册：7 张最新截图 ---
for f in sorted(glob.glob(os.path.join(SHICE_SHOTS, "shot-*-20261205.jpg"))):
    base = os.path.basename(f).replace(".jpg", "")          # shot-1-filter-20261205
    key = base.replace("shot-", "").replace("-20261205", "")  # 1-filter
    save(Image.open(f), f"shice-shot-{key}")

# --- 拾册：图标 ---
save(Image.open(SHICE_ICON).resize((512, 512), Image.LANCZOS), "shice-icon")

print(f"共 {len(done)} 个文件")
for fn, size in done:
    print(f"  {fn}  {size/1024:.0f} KB")
