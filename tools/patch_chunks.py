# -*- coding: utf-8 -*-
"""给 _nuxt chunk 打补丁：硬编码文案 + 路由路径 + 视频封面来源。

只改字符串字面量，不动任何动画逻辑（GSAP / ScrollTrigger / Lenis / WebGL 原样）。
幂等：已经打过补丁的写法不会重复替换，重复执行安全。

补丁清单：
  1. 路由表：/projets/:uid()/ → /apps/:uid()/、/projets/ → /apps/、
     /agence-web-lyon/ → /about/（配合 payload 里的 to 字段，客户端路由才不会 404）
  2. 导航汉堡标签 Menu → 菜单
  3. 导航悬停光标标签 soon → 查看
  4. 关于我区块年份第二项 / 2024 → / 2026（第一项来自 payload 的 agency.startDate）
  5. BaseVideoLoop 封面优先用 posterImage.url，否则会去请求 image.mux.com 外网
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUXT = os.path.join(ROOT, "_nuxt")

# 精选项目动画适配：把「<3 张直接 return」放宽到 <2，并把第 3 张的引用换成占位对象
PATCH_FEATURED_OLD = (
    'x=()=>{if(!o.value||o.value.length<3)return;'
    'a=T.timeline({paused:!0,duration:3}),'
    'a.fromTo(o.value[0].refEl,{x:0},{x:0},0),'
    'a.fromTo(o.value[1].refEl,{x:"-31vw"},{x:0,duration:1,ease:"linear.none"},"<"),'
    'a.fromTo(o.value[2].refEl,{x:"-87vw"},{x:0,duration:2,ease:"linear.none"},"<");'
)
PATCH_FEATURED_NEW = (
    'x=()=>{if(!o.value||o.value.length<2)return;'
    'const _d=(()=>{const _e=document.createElement("div"),_m=document.createElement("div");'
    'return _m.appendChild(document.createElement("img")),'
    '{refEl:_e,refBackground:_e,refImage:_m,'
    '$el:{querySelector:()=>document.createElement("div")}}})(),'
    '_i2=o.value[2]||_d;'
    'a=T.timeline({paused:!0,duration:3}),'
    'a.fromTo(o.value[0].refEl,{x:0},{x:0},0),'
    'a.fromTo(o.value[1].refEl,{x:"-31vw"},{x:0,duration:1,ease:"linear.none"},"<"),'
    'a.fromTo(_i2.refEl,{x:"-87vw"},{x:0,duration:2,ease:"linear.none"},"<");'
)
PATCH_FEATURED_OLD2 = 'o.value[2].refBackground'
PATCH_FEATURED_NEW2 = '_i2.refBackground'
PATCH_FEATURED_OLD3 = '[o.value[2].$el.querySelector(".HomeFeaturedProjectItem-button"),o.value[2].$el.querySelector(".HomeFeaturedProjectItem-details")]'
PATCH_FEATURED_NEW3 = '[_i2.$el.querySelector(".HomeFeaturedProjectItem-button"),_i2.$el.querySelector(".HomeFeaturedProjectItem-details")]'
PATCH_FEATURED_OLD4 = 'o.value[2].refImage'
PATCH_FEATURED_NEW4 = '_i2.refImage'

PATCHES = {
    "C73z-ODR.js": [
        ('path:"/projets/:uid()/"', 'path:"/apps/:uid()/"', "路由 项目详情"),
        ('path:"/projets/"', 'path:"/apps/"', "路由 项目列表"),
        ('path:"/agence-web-lyon/"', 'path:"/about/"', "路由 关于我"),
        ('class:"TheNavigationBurger-label AppSmallText-2 --ttu"},"Menu",512',
         'class:"TheNavigationBurger-label AppSmallText-2 --ttu"},"菜单",512',
         "导航汉堡标签"),
        ('class:"TheNavigation-cursorLabel AppSmallText-1 --ttu --dark"},"soon",-1',
         'class:"TheNavigation-cursorLabel AppSmallText-1 --ttu --dark"},"查看",-1',
         "导航悬停光标标签"),
        ('d=xe(()=>n.video?.muxVideo?.asset?.playbackId?`',
         'd=xe(()=>n.posterImage?.url||(n.video?.muxVideo?.asset?.playbackId?`',
         "视频封面优先 posterImage（开括号）"),
        ('thumbnail.jpg?time=0`:"")', 'thumbnail.jpg?time=0`:"") )',
         "视频封面优先 posterImage（闭括号）"),
    ],
    "C73z-ODR.js": [
        ('" Akaru© "+Jn(ue(o))', '" 王祎© "+Jn(ue(o))', "版权文案硬编码"),
        # 🔴 客户端路由跳转必须能取到目标页的 _payload.json。
        # Nuxt 的 m2() 只在「应用清单的 prerendered 列表里有这个路径」时才加载 payload，
        # 而清单里还是原站的法语路由（/projets/...），没有 /apps/narvyn/、/about/。
        # 结果：站内点击跳转 → 不取 payload → 回退去请求 Sanity（外网）→ 页面空白。
        # 改成总是加载：payload 文件我们每个页面都生成了。
        ('async function m2(t=wo().path){const e=Ph({path:t}),n=kE(e);return n!==void 0?n:e.payload?!0:await AE(t)}',
         'async function m2(t=wo().path){return!0}',
         "客户端路由总是加载目标页 payload"),
        # 🔴 站内链接一律走浏览器默认跳转（整页加载）。
        # kD() 是 Vue Router 的点击守卫：它 preventDefault 后交给客户端路由，
        # 而这套静态镜像的客户端路由取不到目标页 payload（m2 补丁后仍不生效），
        # 结果站内点击跳转后页面空白。返回 false = 不拦截、不 push，浏览器按 href 跳转。
        ('function kD(t){if(!(t.metaKey||t.altKey||t.ctrlKey||t.shiftKey)',
         'function kD(t){return!1;if(!(t.metaKey||t.altKey||t.ctrlKey||t.shiftKey)',
         "路由点击守卫不拦截（站内链接整页跳转）"),
        # 🔴 真正生效的补丁：NuxtLink 的 onClick 直接调 navigate -> 路由 push，
        # 客户端路由取不到目标页 payload（m2 补丁后仍不请求），页面空白。
        # 改成点击时直接整页跳转；target=_blank 的外链保持原行为。
        ('async navigate(m){await Qg(g.value,{replace:o.replace,external:h.value||l.value})}',
         'async navigate(m){if(m&&m.currentTarget&&/_blank/.test(m.currentTarget.getAttribute("target")||""))return;'
         'if(m&&m.preventDefault)m.preventDefault();'
         'window.location.href=typeof g.value=="string"?g.value:s.resolve(g.value).href}',
         "NuxtLink 点击改整页跳转"),
    ],
    # 作品页 hero 按钮的可见文案原本取全局 locales.seeProject（"查看项目"），
    # App 页要显示「下载 v3.5」/「GitHub」，改成优先取 link.title。
    "BrJ8mmLe.js": [
        ('label:k(o).seeProject},e.link,',
         'label:e.link?.title||k(o).seeProject},e.link,',
         "作品页 hero 按钮文案取 link.title"),
    ],
    "Dm_wwX2o.js": [
        ('html:"/ 2024"', 'html:"/ 2026"', "关于我年份第二项"),
        # 精选项目入场/滚动动画写死了「至少 3 张卡片」（o.value.length<3 就 return）。
        # 我们只有 2 个 App，时间线不创建 → 入场动画不播，背景被停在 x:50vw（720px），
        # 首屏右侧整块空白。改成按实际卡片数工作，缺的第 3 张用离屏空元素占位
        # （GSAP 目标存在，不报警告，也没有任何视觉影响）。
        (PATCH_FEATURED_OLD, PATCH_FEATURED_NEW, "精选项目动画适配 2 张卡片（入口）"),
        (PATCH_FEATURED_OLD2, PATCH_FEATURED_NEW2, "精选项目动画适配（第 3 张背景）"),
        (PATCH_FEATURED_OLD3, PATCH_FEATURED_NEW3, "精选项目动画适配（第 3 张按钮/详情）"),
        (PATCH_FEATURED_OLD4, PATCH_FEATURED_NEW4, "精选项目动画适配（第 3 张图片）"),
        # 奖项区块已从内容层删除（别人的奖项 + 商标 GLB）。
        # HomeSticky 的 step3 原本无条件渲染 HomeAwardsHero，awards 为空时会崩，
        # 这里加条件渲染 + 给时间线里的引用加空值保护（保留的动画逻辑不动）。
        ('y(M,E(d.awards,{ref_key:"refStep3Awards",ref:c}),null,16)',
         'd.awards?y(M,E(d.awards,{ref_key:"refStep3Awards",ref:c}),null,16):z("",!0)',
         "奖项区块条件渲染"),
        ('c.value.onProgress({value:b.value<.999?b.value:.999})',
         'c.value?.onProgress?.({value:b.value<.999?b.value:.999})',
         "奖项进度回调空值保护"),
        ('t.add(()=>c.value.playAppearTl(l.direction),"<1")',
         't.add(()=>c.value?.playAppearTl?.(l.direction),"<1")',
         "奖项入场回调空值保护"),
        ('t.fromTo(p.value.querySelector(".HomeAwardsHero-trophee"),{scale:1}',
         't.fromTo(p.value.querySelectorAll(".HomeAwardsHero-trophee"),{scale:1}',
         "奖项奖杯缩放改 querySelectorAll（空集合不报警告）"),
    ],
}


def main():
    total_ok = total_skip = total_miss = 0
    for fname, items in PATCHES.items():
        path = os.path.join(NUXT, fname)
        if not os.path.exists(path):
            print(f"[缺失] {fname} 不存在")
            total_miss += len(items)
            continue
        src = open(path, encoding="utf-8").read()
        changed = False
        for old, new, label in items:
            if new in src and old not in src:
                print(f"  [已打过] {fname}: {label}")
                total_skip += 1
                continue
            n = src.count(old)
            if n == 0:
                print(f"  [找不到] {fname}: {label} -> {old[:60]!r}")
                total_miss += 1
                continue
            src = src.replace(old, new)
            changed = True
            print(f"  [改 {n} 处] {fname}: {label}")
            total_ok += n
        if changed:
            open(path, "w", encoding="utf-8").write(src)

    print(f"\n== 补丁完成：改 {total_ok} 处，已打过 {total_skip} 项，找不到 {total_miss} 项 ==")
    if total_miss:
        sys.exit(1)


if __name__ == "__main__":
    main()
