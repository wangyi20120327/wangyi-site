import{ah as W,ai as Y,r as I,aj as Z,w as X,f as ee,ak as te,al as se,x as y,am as ne,_ as ae,c as oe,d as ie,an as ce,z as le,i as h,j as x,F as re,l as me,L as b,N as pe,n as de,k as C,t as L,ao as T,P as k,ap as ue,aq as $e,ac as l,a0 as c,Y as n,Z as r,a1 as ge,$ as he}from"./C73z-ODR.js";var ye;function fe(){return ye}function xe(e){return typeof e=="function"?e():y(e)}function _(e){if(e instanceof Promise||e instanceof Date||e instanceof RegExp)return e;const t=xe(e);if(!e||!t)return t;if(Array.isArray(t))return t.map(a=>_(a));if(typeof t=="object"){const a={};for(const o in t)if(Object.prototype.hasOwnProperty.call(t,o)){if(o==="titleTemplate"||o[0]==="o"&&o[1]==="n"){a[o]=y(t[o]);continue}a[o]=_(t[o])}return a}return t}var Te="usehead",B=typeof globalThis<"u"?globalThis:typeof window<"u"?window:typeof global<"u"?global:typeof self<"u"?self:{},E="__unhead_injection_handler__";function Ie(){return E in B?B[E]():Y(Te)||fe()}function _e(e,t={}){const a=t.head||Ie();if(a)return a.ssr?a.push(e,t):Ne(a,e,t)}function Ne(e,t,a={}){const o=I(!1),$=I({});Z(()=>{$.value=o.value?{}:_(t)});const p=e.push($.value,a);return X($,u=>{p.patch(u)}),ne()&&(ee(()=>{p.dispose()}),te(()=>{o.value=!0}),se(()=>{o.value=!1})),p}var ve=e=>typeof e=="function",Se=(e,t)=>{if(!e)return;const a=W(()=>ve(e)?e():e);_e(()=>a.value?{script:[{type:"application/ld+json",innerHTML:JSON.stringify(a.value,null,"")}]}:{},t)};const be={property:"name"},Ce={key:1,class:"Breadcrumbs-itemLink AppSmallText-1 active --dark"},Le={property:"name"},ke={__name:"Breadcrumbs",props:{title:{type:String,default:null},page:{type:String,default:null}},setup(e){const{locale:t}=oe(),o=ue().public.baseUrl,$=e,p=ie(),N=ce(),u=I([]),v=()=>{const i=[];let f=p.name;return p?.params?.uid&&(f=f?.replace("-uid","")),[N.getRoutes().find(d=>d.name===f),p].forEach((d,M)=>{let s=d.path;s.split("/")[1]===t.value&&(s=s.split("/").slice(2).join(" ")),s=s.replace(/\//g," "),s=s.replaceAll("-"," "),s=s.replace(":uid()",""),s=s.charAt(0).toUpperCase()+s.slice(1),s.includes("?")&&(s=s.split("?")[0]),M===1&&(s=s.replace(i[0].title,"")),i.push({title:s,...d,path:d?.path?.endsWith("/")?d.path:d?.path+"/"})}),i};return Se(()=>{const i=v();return{"@context":"https://schema.org","@type":"BreadcrumbList",itemListElement:[{"@type":"ListItem",position:1,name:i[0]?.title,item:o+i[0]?.path},{"@type":"ListItem",position:2,name:i[1]?.title}]}}),le(()=>{u.value=v()}),(i,f)=>{const S=$e;return h(),x("ol",{class:b(["Breadcrumbs",`--page-${$.page}`])},[(h(!0),x(re,null,me(y(u),(m,g)=>(h(),x("li",{key:g,class:b(["Breadcrumbs-item",{"--grey":g===0}])},[g!==y(u).length-1?(h(),pe(S,{key:0,class:"Breadcrumbs-itemLink AppSmallText-1",to:m.path,"aria-label":`Back to ${(i._.provides[T]||i.$route).fullPath===m.path&&e.title!==null?e.title:m.title}`},{default:de(()=>[C("span",be,L((i._.provides[T]||i.$route).fullPath===m.path&&e.title!==null?e.title:m.title),1)]),_:2},1032,["to","aria-label"])):k("",!0),g===y(u).length-1?(h(),x("div",Ce,[C("span",Le,L((i._.provides[T]||i.$route).fullPath===m.path&&e.title!==null?e.title:m.title),1)])):k("",!0)],2))),128))],2)}}},ze=ae(ke,[["__scopeId","data-v-e45e4f7f"]]),Je=e=>t=>!!t&&e in t&&!!t[e],Be=e=>e!==null&&typeof e=="object"&&!Array.isArray(e),Ke=e=>Be(e)?Object.keys(e).length===0:!1,A="sliceTitleText",Ee="SliceTitleText",Me=n`
_type == "${A}" => {
  "type": "${A}",
  "componentName": "${Ee}",
  anchor,
  "theme": {
    ${l}
  },
  padding,
  title,
  "text": text[] {
    ${c}
  }
}
`,j="sliceImage",We=n`
_type == "${j}" => {
  "type": "${j}",
  anchor,
  isFullscreen == true => {
    "componentName": "SliceImageFullscreen"
  },
  isFullscreen == false => {
    "componentName": "SliceSingleImage",
    "theme": {
      ${l}
    },
    padding
  },
  "image": image {
    ${r}
  }
}
`,R="sliceImagesSlider",Ae="SliceSlider",Ye=n`
_type == "${R}" => {
  "type": "${R}",
  "componentName": "${Ae}",
  anchor,
  "theme": {
    ${l}
  },
  padding,
  "images": images[] {
    ${r}
  }
}
`,w="sliceGridImagesTitleText",Ze=n`
_type == "${w}" => {
  "type": "${w}",
  anchor,
  count(images) == 2 => { "componentName": "Slice2ColImagesText" },
  count(images) == 3 => { "componentName": "SliceGrid3ImagesText" },
  count(images) == 4 => { "componentName": "SliceGrid4ImagesText" },
  title,
  "text": text[] {
    ${c}
  },
  "theme": {
    ${l}
  },
  reverseLayout,
  "images": images[] {
    ${r}
  }
}
`,V="slice1ColImages",je="Slice1ColImages",Xe=n`
_type == "${V}" => {
  "type": "${V}",
  "componentName": "${je}",
  anchor,
  "theme": {
    ${l}
  },
  padding,
  "images": images[] {
    ${ge}
  }
}
`,P="sliceVideo",et=n`
_type == "${P}" => {
  "type": "${P}",
  anchor,
  isFullscreen == true => {
    "componentName": "SliceVideoFullscreen"
  },
  isFullscreen == false => {
    "componentName": "SliceVideo",
    "theme": {
      ${l}
    },
  },
  hasControls,
  "video": {
    _type,
    video {
      muxVideo{..., asset->},
    },
  },
}
`,F="sliceImageTitleText",Re="SliceImageTitleText",tt=n`
_type == "${F}" => {
  "type": "${F}",
  "componentName": "${Re}",
  anchor,
  "theme": {
    ${l}
  },
  padding,
  title,
  "text": text[] {
    ${c}
  },
  "image": image {
    ${r}
  }
}
`,H="sliceVideoTitleText",we="SliceVideoTitleText",st=n`
_type == "${H}" => {
  "type": "${H}",
  "componentName": "${we}",
  anchor,
  "theme": {
    ${l}
  },
  padding,
  title,
  "text": text[] {
    ${c}
  },
  "video": {
    _type,
    "video": { video { muxVideo{..., asset->} } },
    "posterImage": posterImage {..., asset->}
  },
}
`,U="sliceTitleListTextImage",Ve="ExpertiseTitleListTextImage",nt=n`
_type == "${U}" => {
  "type": "${U}",
  "componentName": "${Ve}",
  anchor,
  title,
  "list": list[] {
    title,
    "text": text[] {
      ${c}
    }
  },
  "text": text[] {
    ${c}
  },
  "images": images[] {
    ${r}
  },
  "theme": {
    ${l}
  },
}
`,O="sliceTitleList",Pe="ExpertiseTitleList",at=n`
_type == "${O}" => {
  "type": "${O}",
  "componentName": "${Pe}",
  anchor,
  title,
  "list": list[] {
    title,
    "text": text[] {
      ${c}
    }
  },
  showLine
}
`,Q="sliceTextImage",Fe="ExpertiseImageText",ot=n`
_type == "${Q}" => {
  "type": "${Q}",
  "componentName": "${Fe}",
  anchor,
  "text": text[] {
    ${c}
  },
  "image": image {
    ${r}
  }
}
`,G="sliceTitleTextAccordeon",He="ExpertiseTitleTextAccordeon",it=n`
_type == "${G}" => {
  "type": "${G}",
  "componentName": "${He}",
  anchor,
  title,
  "text": text[] {
    ${c}
  },
  "accordeon": accordeon[] {
    title,
    "text": text[] {
      ${c}
    }
  },
  "image": image {
    ${r}
  }
}
`,q="sliceTitleImagesTextCondensed",Ue="ExpertiseTitleImagesTextCondensed",ct=n`
_type == "${q}" => {
  "type": "${q}",
  "componentName": "${Ue}",
  anchor,
  title,
  subtitle,
  "text": text[] {
    ${c}
  },
  "images": images[] {
    ${r}
  }
}
`,D="sliceTitleCards",Oe="ExpertiseTitleCards",lt=n`
_type == "${D}" => {
  "type": "${D}",
  "componentName": "${Oe}",
  anchor,
  title,
  "cards": cards[] {
    title,
    "text": text[] {
      ${c}
    }
  }
}
`,z="sliceProjectsSlider",Qe="ExpertiseProjectsSlider",rt=n`
_type == "${z}" => {
  "type": "${z}",
  "componentName": "${Qe}",
  anchor,
  title,
  padding,
  "projects": projects[] {
    ...project->{_id, slug, title, baseline, date, "image": image{${r}}, "category": categories[0]->title},
    "theme": {
      ${l}
    },
  }
}
`,J="sliceTitleTextButton",Ge="ExpertiseTitleTextButton",mt=n`
_type == "${J}" => {
  "type": "${J}",
  "componentName": "${Ge}",
  anchor,
  padding,
  title,
  "text": text[] {
    ${c}
  },
  "button": button {
    ${he}
  },
  "theme": {
    ${l}
  },
}
`,K="sliceSeparator",qe="ExpertiseSeparator",pt=n`
_type == "${K}" => {
  "type": "${K}",
  "componentName": "${qe}",
  anchor,
  "theme": {
    ${l}
  },
  padding
}
`;export{ze as _,We as a,Ye as b,Ze as c,Xe as d,et as e,tt as f,st as g,Je as h,Ke as i,nt as j,at as k,ot as l,it as m,ct as n,lt as o,rt as p,mt as q,pt as r,Me as s};
