import{av as a,a0 as n,a2 as r,ag as o}from"./C73z-ODR.js";import{f as g}from"./BPF0Z1z8.js";const c=a`*[slug.current == $uid && language == $language][0]`,i=a`*[slug.current == $uid && _type == "page" && language == $language] | order(_updatedAt desc)[0]{
  "title": title,
  "content": content[] {
    ${n}
  },
  ${r},
  ${o}
}`,p=async(e,s)=>{const t=await e.fetch(i,s);return t&&(t?._translations&&(t._translations=g(t._translations)),t.seo||(t.seo={title:t.title,description:t.title})),t};export{p as g,c as p};
