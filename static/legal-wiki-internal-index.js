"use strict";
(() => {
 const el=id=>document.getElementById(id), category=el("index-category"), sub=el("index-sub");
 let topics=[], page=1, total=0, size=50, request=0, detailRequest=0;
 const opt=(value,label)=>{const o=document.createElement("option");o.value=value;o.textContent=label;return o};
 function subs(){sub.replaceChildren(opt("","전체"));const t=topics.find(x=>x.id===category.value);if(t)t.subs.forEach(s=>sub.append(opt(s.id,s.label)))}
 async function fetchData(url){const r=await fetch(url,{credentials:"same-origin",cache:"no-store"});if(!r.ok)throw Error(String(r.status));return r.json()}
 async function detail(id){const url=new URL(location.href);url.searchParams.set("revision",String(id));history.replaceState(null,"",url);const token=++detailRequest;const box=el("index-detail");box.hidden=false;el("index-title").textContent="조회 중";el("index-original").textContent="";el("index-proposal").textContent="";
 try{const d=await fetchData("/api/wiki/v2/index/"+encodeURIComponent(id));if(token!==detailRequest)return;
 el("index-title").textContent=d.item.title;el("index-original").textContent=d.item.body_markdown;el("index-proposal").textContent=d.proposal?.proposed_body||"편집안 없음";box.scrollIntoView({block:"nearest"});}
 catch(e){if(token===detailRequest)el("index-title").textContent="자료 조회 실패 ("+e.message+")"}}
 async function load(){const token=++request;const params=new URLSearchParams({page:String(page)});if(category.value)params.set("category",category.value);if(sub.value)params.set("sub",sub.value);
 el("index-status").textContent="목차 조회 중";el("index-list").replaceChildren();el("index-detail").hidden=true;++detailRequest;
 try{const d=await fetchData("/api/wiki/v2/index?"+params);if(token!==request)return;
 if(!topics.length){topics=d.topics;topics.forEach(t=>category.append(opt(t.id,t.label+" ("+t.count+")")));subs()}
 total=d.total;size=d.page_size;el("index-status").textContent=total+"건 · "+page+" / "+Math.max(1,Math.ceil(total/size))+"쪽";
 for(const r of d.items){const b=document.createElement("button");b.type="button";b.textContent=r.id+" · "+r.title+" · "+r.status+(r.has_proposal?" · 편집안":"");b.style.cssText="display:block;width:100%;text-align:left;margin:6px 0";b.addEventListener("click",()=>detail(r.id));el("index-list").append(b)}
 }catch(e){if(token===request)el("index-status").textContent=e.message==="401"?"로그인이 필요합니다.":e.message==="403"?"내부 검수 권한이 필요합니다.":"목차 조회 실패 ("+e.message+")"}
 if(token===request){el("index-prev").disabled=page<=1;el("index-next").disabled=page*size>=total}}
 category.addEventListener("change",()=>{subs();page=1;load()});sub.addEventListener("change",()=>{page=1;load()});
 el("index-filters").addEventListener("submit",e=>{e.preventDefault();page=1;load()});
 el("index-prev").addEventListener("click",()=>{if(page>1){page--;load()}});
 el("index-next").addEventListener("click",()=>{if(page*size<total){page++;load()}});load();
 const initial=new URLSearchParams(location.search).get("revision");if(initial&&/^\d{1,12}$/.test(initial))detail(initial);
})();