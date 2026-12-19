import{_ as q,h as R,i as M,s as V,a as z,b as F,c as N,d as Y,e as G,f as X,g as J,j as K,k as U,l as Z,m as ee,n as te,o as oe,p as se,q as ae,r as re}from"./DRHI0TRn.js";import{_ as I,O as w,M as S,C as W,a as ne,s as le,r as c,z as L,y as u,h as ie,i as p,j as g,k as a,m,L as A,N as C,q as H,x as k,P as $,t as T,F as ce,l as ue,H as pe,D as _e,J as me,I as de,Q as fe,g as ge,e as ke,f as ve,n as he,p as ye,v as Te,G as $e,Y as O,af as xe,Z as Be,a0 as be,ac as we,a2 as Se,ag as We,a3 as Ae,d as Ce,ad as He,a4 as Ie,a5 as Le,R as Oe}from"./C73z-ODR.js";import{_ as je}from"./C0wiM8IF.js";import{f as Pe,u as De}from"./BPF0Z1z8.js";import"./BOYwe3xG.js";import"./Wv2onjQA.js";import"./BkLO4L9L.js";import"./xOM7m0wK.js";import"./CsIFTwtb.js";import"./CsdgqqiG.js";import"./EgxYacRw.js";import"./xRTwY3In.js";import"./BnsSXjRS.js";import"./ClCjmrsk.js";import"./CZOyiwCp.js";import"./BEB45bFD.js";import"./hwrlbSFS.js";import"./DxSFInZ6.js";import"./CN83SXKL.js";import"./BRXj9BUn.js";import"./BISFVD7Q.js";import"./DW7voEo4.js";const Ee={class:"WorkHero-container"},Qe={class:"WorkHero-title"},qe={class:"WorkHero-titleBottom"},Re={class:"WorkHero-details"},Me={class:"WorkHero-imageContainer"},Ve={class:"WorkHero-bottom"},ze={class:"WorkHero-types AppText-18"},Fe={class:"WorkHero-description AppText-21 --dark"},Ne={__name:"WorkHero",props:{title:W,baseline:W,date:W,image:w,categories:S,text:S,link:w,skills:S,theme:w},setup(v){const n=ne(),{locales:o}=le(n),r=c(null),t=c(null),s=c(null),_=c(null),i=c(null);let l={};const e=v;L(()=>{h()});const h=()=>{l=u.timeline({paused:!0}),r.value&&l.add(r.value?.runAnimation,.7+.2),t.value&&(l.fromTo(t.value,{scaleX:0},{scaleX:1,ease:"power2.inOut",duration:1,stagger:.2},.7),s.value&&l.fromTo(s.value,{y:"-10rem"},{y:0,ease:"power4.out",duration:1.2,stagger:.15},.7+.3),_.value&&i.value&&l.fromTo([_.value,i.value],{y:"-10rem"},{y:0,ease:"power4.out",duration:1.2,stagger:.15},.7+.4))},x=()=>{l.play()};return(B,y)=>{const f=q,d=_e,b=me,j=de,P=fe,D=ge("observe");return ie((p(),g("div",{class:A(["WorkHero",[e.theme.isDark?"--white":"--dark",{"--bg-terra":e.theme.bgColor==="#E49366"}]]),style:pe({"background-color":e.theme.bgColor})},[a("div",Ee,[m(f,{page:"work"}),a("div",Qe,[m(d,{class:A(["AppTitle-2 --dark",{"--longTitle":e.title.length>15}]),html:e.title,tag:"h1","auto-play":!0,animation:"title-hero",delay:.1},null,8,["class","html"]),e.link?(p(),C(b,H({key:0,ref_key:"refButton",ref:r,class:["WorkHero-button",{"--longTitle":e.title.length>15}],label:e.link?.title||k(o).seeProject},e.link,{"start-visible":!1}),null,16,["class","label"])):$("",!0)]),a("div",{ref_key:"refLine",ref:t,class:"WorkHero-line"},null,512),a("div",qe,[a("h2",{ref_key:"refBaseline",ref:s,class:"WorkHero-baseline AppTitle-3 --fwl --dark"},T(e.baseline),513),a("div",Re,[e.categories?(p(),g("span",{key:0,ref_key:"refCategory",ref:_,class:"WorkHero-category AppSmallText-1 --dark"},T(e.categories[0].title),513)):$("",!0),a("span",{ref_key:"refYear",ref:i,class:"WorkHero-year AppYear"},T(e.date),513)])]),a("div",Me,[m(j,H(e.image,{"mockup-width":1380,"mockup-height":776,class:"WorkHero-image",sizes:"xs:100vw sm:100vw md:100vw lg:100vw xl:100vw"}),null,16)]),a("div",Ve,[a("ul",ze,[(p(!0),g(ce,null,ue(e.skills,(E,Q)=>(p(),g("li",{key:Q,class:"--fwsb --dark"},T(E),1))),128))]),a("div",Fe,[m(P,{blocks:e.text},null,8,["blocks"])])])])],6)),[[D,{onEnter:x}]])}}},Ye=I(Ne,[["__scopeId","data-v-7da8b36f"]]),Ge={__name:"WorkBackButton",setup(v){const n=$e(),{desktop:o}=ke(),r=c(),t=c(),s=c(),_=c(),i=c(!0);ve(()=>{n.off("scroll",l)}),L(()=>{n.on("scroll",l)});const l=({value:y})=>{const f=document.querySelector(".TheFooterBloc"),d=document.querySelector(".WorkHero");d&&(y+f.getBoundingClientRect().height>document.body.scrollHeight-window.innerHeight||y<d.getBoundingClientRect().height/2?i.value&&h():i.value||e())},e=()=>{r?.value&&(u.fromTo(r.value,{scale:0},{scale:1,ease:"power2.inOut",duration:.5}),i.value=!0)},h=()=>{r?.value&&(u.to(r.value,{scale:0,duration:.5,ease:"power2.inOut"}),i.value=!1)},x=()=>{o.value&&(u.to(t.value,{scale:0,duration:.5,ease:"power2.inOut"}),u.fromTo(_.value.$el,{rotate:0,autoAlpha:1},{rotate:90,autoAlpha:0,duration:.5,ease:"power2.inOut"}),u.fromTo(s.value?.$el,{autoAlpha:0,rotate:-90},{autoAlpha:1,rotate:0,duration:.5,ease:"power2.inOut"}))},B=()=>{o.value&&(u.to(t.value,{scale:1,duration:.5,ease:"power2.inOut"}),u.fromTo(s.value?.$el,{autoAlpha:1,rotate:0},{rotate:90,autoAlpha:0,overwrite:!0,duration:.5,ease:"power2.inOut"}),u.fromTo(_.value?.$el,{rotate:-90,autoAlpha:0},{rotate:0,autoAlpha:1,overwrite:!0,duration:.5,ease:"power2.inOut"}))};return(y,f)=>{const d=ye,b=Te;return p(),g("div",{ref_key:"refButton",ref:r,class:A(["WorkBackButton",[{"--isVisible":k(i)}]])},[m(b,{class:"WorkBackButton-button",to:{name:"works"},title:"Go back to works page",onMouseenter:x,onMouseleave:B},{default:he(()=>[f[0]||(f[0]=a("div",{class:"WorkBackButton-buttonBorder"},null,-1)),a("div",{ref_key:"refBtnBg",ref:t,class:"WorkBackButton-buttonBackground"},null,512),m(d,{ref_key:"refCrossDark",ref:s,name:"cross",class:"WorkBackButton-buttonSvg --dark"},null,512),m(d,{ref_key:"refCrossLight",ref:_,name:"cross",class:"WorkBackButton-buttonSvg --light"},null,512)]),_:1})],2)}}},Xe=I(Ge,[["__scopeId","data-v-c478e767"]]),Je=O`*[_type == "project" && slug.current == $uid && language == $language][0]`,Ke=O`*[_type == "project" && slug.current == $uid && language == $language] | order(_updatedAt desc)[0]{
  "hero": {
    "title": title,
    "baseline": baseline,
    "date": date,
    "link": link {
      ${xe}
    },
    "image": image{ ${Be} },
    "categories": categories[]->{ _id, slug, title},
    "text": heroText[] {
      ${be}
    },
    "skills": heroSkills[],
    "theme": {
      ${we}
    },
  },
  "slices": slices[] {
    ${V},
    ${z},
    ${F},
    ${N},
    ${Y},
    ${G},
    ${X},
    ${J},
    ${K},
    ${U},
    ${Z},
    ${ee},
    ${te},
    ${oe},
    ${se},
    ${ae},
    ${re}
  },
  ${Se},
  ${We}
}`,Ue=async(v,n)=>{const o=await v.fetch(Ke,n);return o&&(o?.slices?.filter(t=>t.type==="sliceImagesSlider")?.forEach(t=>{t.images?.length===3&&(t.images=[...t.images,...t.images])}),o._translations&&(o._translations=Pe(o._translations)),o.slices=o.slices?.filter(R("type")).filter(t=>!M(t))),o},Ze={class:"WorkPage"},et=Ae({__name:"index",async setup(v){let n,o;const r=Ce(),t=He(),{data:s}=([n,o]=Ie(()=>De(Je,Ue,r?.params?.uid?.toString())),n=await n,o(),n);return s.value?._translations&&t(s.value._translations),s.value?.seo&&Le(s.value.seo),(_,i)=>{const l=Ye,e=je,h=Xe;return p(),g("div",Ze,[k(s)?.hero?(p(),C(l,Oe(H({key:0},k(s).hero)),null,16)):$("",!0),k(s)?.slices?(p(),C(e,{key:1,slices:k(s).slices},null,8,["slices"])):$("",!0),m(h)])}}}),xt=I(et,[["__scopeId","data-v-09455c30"]]);export{xt as default};
