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
        # 必须整条替换：拆成「开括号 / 闭括号」两条时，闭括号那条的 new 包含 old，
        # 重跑时 old 判定失效 → 每跑一次就多叠一层 ")"，把 chunk 改坏。
        ('d=xe(()=>n.video?.muxVideo?.asset?.playbackId?`/image.mux.com/${n.video?.muxVideo?.asset?.playbackId}/thumbnail.jpg?time=0`:"")',
         'd=xe(()=>n.posterImage?.url||(n.video?.muxVideo?.asset?.playbackId?`/image.mux.com/${n.video?.muxVideo?.asset?.playbackId}/thumbnail.jpg?time=0`:"") )',
         "视频封面优先 posterImage（整条替换）"),
        ('" Akaru© "+Jn(ue(o))', '" 王祎© "+Jn(ue(o))', "版权文案硬编码"),
        # 已移除的补丁（2026-xx 修复）：
        # 原先有 3 条补丁把站内跳转改成整页刷新（isPrerendered 永远为真、
        # 点击守卫不拦截、NuxtLink 直接 window.location.href），理由是
        # 「客户端路由取不到目标页 _payload.json」。
        # 真实原因：_nuxt/builds/meta/*.json 里的 prerendered 清单还是原站的
        # 法语路由（/projets/...、/agence-web-lyon），里面没有本站的
        # /apps/narvyn、/apps/shice、/about，于是 Nuxt 认为这些路由不是预渲染的，
        # 不去取 _payload.json，客户端路由就空白。
        # 现在清单已改成真实路由（见 tools/patch_build_meta.py），
        # payload 文件也都在，客户端路由可以正常工作，
        # 所以这 3 条补丁全部回退，恢复 Vue Router 的正常点击处理。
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
        # 项目列表卡片图框比例：原模板桌面端把 mockup-height 取成 445，
        # 图框比例变成 480/445=1.079，和容器 aspect-ratio 1280/720=1.778 不符，
        # 图片被放大裁切，只剩中心一小块，两侧留出大片素材自身的平色底
        # （表现为用户说的「大黑边框」）。改回 270 = 480/270=1.778，
        # 与容器比例、与 SSR HTML 内联值三者一致，零裁切、无 hydration 不一致。
        ('"mockup-width":480,"mockup-height":P(x)?445:270,sizes:"xs:100vw sm:50vw md:0vw lg:50vw xl:50vw"',
         '"mockup-width":480,"mockup-height":270,sizes:"xs:100vw sm:50vw md:0vw lg:50vw xl:50vw"',
         "项目列表图框比例 445->270（对齐容器 1280/720）"),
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
        # old 带前导方括号：否则 old 是 new 的子串，重跑会不停叠加 d.awards? 前缀。
        ('[y(M,E(d.awards,{ref_key:"refStep3Awards",ref:c}),null,16)',
         '[d.awards?y(M,E(d.awards,{ref_key:"refStep3Awards",ref:c}),null,16):z("",!0)',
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
            if old in new:
                # 危险：new 包含 old 时，"old not in src" 永远为假，
                # 重跑会把补丁重复叠加进 chunk。宁可跳过，也绝不改坏产物。
                print(f"  [不安全·跳过] {fname}: {label} -> old 是 new 的子串")
                total_miss += 1
                continue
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
