import{_ as b,O as C,M as y,C as v,r as $,z as H,y as A,h as P,i,j as d,k as o,m as r,q as g,L as p,t as Q,P as x,H as D,I as q,D as B,Q as j,g as z,Y as k,Z as L,a0 as R,ac as V,a2 as N,ag as M,a3 as O,d as G,ad as K,a4 as U,a5 as W,x as _,N as T,R as Y}from"./C73z-ODR.js";import{_ as Z,h as F,i as J,a as X,j as ee,k as te,l as se,m as ae,n as ie,o as oe,p as re,q as le,r as ne,s as ce,e as me,b as pe,c as _e,d as ue,f as de,g as xe}from"./DRHI0TRn.js";import{f as u}from"./DOPTgR5v.js";import{_ as ge}from"./C0wiM8IF.js";import{f as he,u as fe}from"./BPF0Z1z8.js";import"./BOYwe3xG.js";import"./Wv2onjQA.js";import"./BkLO4L9L.js";import"./xOM7m0wK.js";import"./CsIFTwtb.js";import"./CsdgqqiG.js";import"./EgxYacRw.js";import"./xRTwY3In.js";import"./BnsSXjRS.js";import"./ClCjmrsk.js";import"./CZOyiwCp.js";import"./BEB45bFD.js";import"./hwrlbSFS.js";import"./DxSFInZ6.js";import"./CN83SXKL.js";import"./BRXj9BUn.js";import"./BISFVD7Q.js";import"./DW7voEo4.js";const ye={class:"ExpertiseHero-images"},ve={class:"ExpertiseHero-imageContainer --left"},$e={class:"ExpertiseHero-imageContainer --right"},Te={class:"ExpertiseHero-content"},be={key:0,class:"ExpertiseHero-subtitle"},ke={__name:"ExpertiseHero",props:{title:v,subtitle:v,text:y,images:y,theme:C},setup(l){const s=$(null),t=$(null),e=l;let n={};H(()=>{a()});const a=()=>{u.init(s.value),u.init(t.value);const c=1;n=A.timeline({paused:!0}).add(u.animate(s.value),c).add(u.animate(t.value),c+.15)},h=()=>{n.play()};return(c,f)=>{const m=q,E=Z,w=B,S=j,I=z("observe");return P((i(),d("div",{class:p(["ExpertiseHero",{"--bg-terra":e.theme.bgColor==="#E49366"}]),style:D({"background-color":e.theme.bgColor})},[o("div",ye,[o("div",ve,[r(m,g({class:"ExpertiseHero-image"},e?.images?.[0],{"mockup-width":590,"mockup-height":590}),null,16)]),o("div",$e,[r(m,g({class:"ExpertiseHero-image --tablet-up-only"},e?.images?.[1],{"mockup-width":320,"mockup-height":320,sizes:"xs:1vw sm:1vw md:30vw lg:20vw xl:20vw xxl:20vw 2xl:20vw"}),null,16)])]),o("div",Te,[r(E,{class:"ExpertiseHero-breadcrumbs",page:"expertise"}),r(w,{class:p(["ExpertiseHero-title AppTitle-10",e.theme.isDark?"--white":"--dark"]),html:e.title,tag:"h1","auto-play":!0,animation:"title-hero",delay:.1},null,8,["class","html"]),e.subtitle?(i(),d("div",be,[o("h2",{ref_key:"refSubtitle",ref:s,class:p(["AppTitle-7 --fwl",e.theme.isDark?"--white":"--dark"])},Q(e.subtitle),3)])):x("",!0),e.text?(i(),d("div",{key:1,ref_key:"refText",ref:t,class:p(["ExpertiseHero-text AppText-11",e.theme.isDark?"--white":"--dark"])},[r(S,{blocks:e.text},null,8,["blocks"])],2)):x("",!0)])],6)),[[I,{onEnter:h}]])}}},Ee=b(ke,[["__scopeId","data-v-33146b10"]]),we=k`*[_type == "expertise" && slug.current == $uid && language == $language][0]`,Se=k`*[_type == "expertise" && slug.current == $uid && language == $language] | order(_updatedAt desc)[0]{
  "hero": {
    "title": heroTitle,
    "subtitle": heroSubtitle,
    "images": heroImages[]{
      ${L}
    },
    "text": heroText[] {
      ${R}
    },
    "theme": {
      ${V}
    },
  },
  "slices": slices[] {
    ${X},
    ${ee},
    ${te},
    ${se},
    ${ae},
    ${ie},
    ${oe},
    ${re},
    ${le},
    ${ne},
    ${ce},
    ${me},
    ${pe},
    ${_e},
    ${ue},
    ${de},
    ${xe}
  },
  ${N},
  ${M}
}`,Ie=async(l,s)=>{const t=await l.fetch(Se,s);return t&&(t._translations&&(t._translations=he(t._translations)),t.slices=t.slices?.filter(F("type")).filter(e=>!J(e))),t},Ce={class:"ExpertisePage"},He=O({__name:"index",async setup(l){let s,t;const e=G(),n=K(),{data:a}=([s,t]=U(()=>fe(we,Ie,e?.params?.uid?.toString())),s=await s,t(),s);return a.value?._translations&&n(a.value._translations),a.value?.seo&&W(a.value.seo),(h,c)=>{const f=Ee,m=ge;return i(),d("div",Ce,[_(a)?.hero?(i(),T(f,Y(g({key:0},_(a).hero)),null,16)):x("",!0),_(a)?.slices?(i(),T(m,{key:1,slices:_(a).slices},null,8,["slices"])):x("",!0)])}}}),et=b(He,[["__scopeId","data-v-c214bf95"]]);export{et as default};
