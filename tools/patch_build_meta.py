# -*- coding: utf-8 -*-
"""把 _nuxt/builds/meta/*.json 的 prerendered 清单改成本站真实路由。

为什么必须改：Nuxt 运行时用这个清单判断「某个路径是不是预渲染过的」，
只有清单里的路径才会去取同目录的 _payload.json。
清单原本还是原站的法语路由（/projets/...、/agence-web-lyon、/expertises/...），
里面没有本站的 /apps/narvyn、/apps/shice、/about，
于是客户端路由认为这些页面不是预渲染的，不取 payload，跳过去就是空白页。

清单里的路径不带结尾斜杠（AE() 会把结尾的 / 去掉后再比对）。

幂等：已经是目标清单就跳过。
"""
import glob
import io
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROUTES = ["/", "/about", "/apps/narvyn", "/apps/shice"]

for path in sorted(glob.glob(os.path.join(ROOT, "_nuxt", "builds", "meta", "*.json"))):
    d = json.load(io.open(path, encoding="utf-8"))
    if d.get("prerendered") == ROUTES:
        print(f"  [已打过] {os.path.relpath(path, ROOT)}")
        continue
    old = d.get("prerendered")
    d["prerendered"] = ROUTES
    io.open(path, "w", encoding="utf-8").write(
        json.dumps(d, ensure_ascii=False, separators=(",", ":")))
    print(f"  [改] {os.path.relpath(path, ROOT)}: {len(old) if old else 0} 条 -> {len(ROUTES)} 条")
    print(f"      {ROUTES}")
