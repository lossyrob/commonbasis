"use strict";
const $ = id => document.getElementById(id);
const D = JSON.parse($("data").textContent), W = D.now, items = W.items;
const repo = "https://github.com/lossyrob/commonbasis";
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const iconPaths = {
  search:"M17 17l5 5 M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0",
  chevron:"M9 5l7 7-7 7", arrow:"M4 12h16m-7-7 7 7-7 7", out:"M5 19 19 5M6 5h13v13",
  ready:"M5 4h14v16H5zM9 9h6m-6 5h4M9 2v4m6-4v4",
  waiting:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M12 6v6l4 2",
  conditional:"M5 4v10q0 4 4 4h5M5 6h9M12 3l3 3-3 3m0 6 3 3-3 3M20 6h.1M20 18h.1",
  done:"M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M7 12l3 3 7-7",
  edit:"M14 5l5 5M4 20l5-1L21 7l-5-5L4 14z",
  science:"M8 3h8m-6 0v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8",
  flag:"M5 22V3q4-2 8 0t7 0v11q-3 2-7 0t-8 0",
  talk:"M5 4h14q2 0 2 2v10q0 2-2 2H9l-5 4V6q0-2 1-2M8 9h9m-9 4h5",
  branch:"M6 7v10M6 15q0-4 5-4h3q4 0 4-4m-9-3a3 3 0 1 1-6 0 3 3 0 1 1 6 0m12 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0M9 20a3 3 0 1 1-6 0 3 3 0 1 1 6 0"
};
function icon(name,size=17) {
  return `<svg aria-hidden="true" width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="${iconPaths[name]}"/></svg>`;
}
const chevron = `<span class="chev">${icon("chevron",15)}</span>`;
const tag = (label, tone="gray") => `<span class="tag ${tone}">${esc(label)}</span>`;
const detail = id => `data-open="${esc(id)}"`;
const task = key => "task:" + key;
const status = (key,w=W) => w.done.includes(key) ? "Evidence recorded" : w.waiting.includes(key) ? "Waiting" : w.ready.includes(key) ? "Ready" : "Conditional";
const tones = {"Evidence recorded":"blue", Waiting:"amber", Ready:"green", Conditional:"purple", Intent:"green", Design:"blue", Experiments:"purple", Feedback:"amber"};
const toDate = val => new Date(val).toLocaleString("en-US",{month:"short",day:"numeric",year:"numeric",hour:"numeric",minute:"2-digit",timeZoneName:"short"});
function sourcePath(id){
  const indexed=sources.get(id)?.path;
  if(indexed)return indexed;
  // A file name can contain a literal hash. Try the longest path before dropping a fragment.
  for(let path=id;path;){
    if(Object.hasOwn(D.docs,path)||Object.hasOwn(D.sourceStates||{},path))return path;
    const hash=path.lastIndexOf("#");
    if(hash<0)break;
    path=path.slice(0,hash);
  }
  return "";
}
function fileURL(id,path=sourcePath(id)){
  const state=D.sourceStates?.[path];
  if(state!=="saved"&&state!=="edited")return "";
  const section=state==="edited"||path==="NEXT.md"?"":id.slice(path.length);
  return `${repo}/blob/${D.revision}/${path.split("/").map(encodeURIComponent).join("/")}${section}`;
}
function sourceLabel(path){
  if(!D.sourceStates)return "Revision unavailable";
  if(D.sourceStates[path]==="local")return "Local only";
  if(path==="NEXT.md")return "Expanded plan";
  return D.sourceStates[path]==="edited"?"Local edits":"";
}
const outside = (link,label) => `<a class="link" rel="noreferrer" target="_blank" href="${esc(link)}">${esc(label)} ${icon("out",14)}</a>`;
const slug = text => text.toLowerCase().replace(/[^\p{L}\p{N} _-]/gu,"").replace(/ /g,"-");
const sources = new Map();
function group(path) {
  if(path.startsWith("feedback/")) return "Feedback";
  if(path.startsWith("experiments/")) return "Experiments";
  if(path.startsWith("docs/intent/")) return "Intent";
  if(path.startsWith("docs/design/")) return "Design";
  return "Records";
}
function resolve(path,link) {
  if(/^https:\/\//.test(link)) return link;
  if(/^[a-z]+:|^[/\\]/i.test(link)) return "";
  const [name,hash] = link.split("#");
  const parts = path.split("/");
  if(name) {
    parts.pop();
    for(const x of name.split("/")) {
      if(x==="..") { if(!parts.length) return ""; parts.pop(); }
      else if(x && x!==".") parts.push(x);
    }
  }
  let target = parts.join("/");
  // Markdown references may encode a space or a literal hash in a filename.
  if(!sourcePath(target)&&target.includes("%")){
    try {
      const decoded=decodeURIComponent(target);
      if(sourcePath(decoded))target=decoded;
    } catch { /* Leave non-URL percent signs alone. */ }
  }
  if(D.docs[target+"/README.md"]) target+="/README.md";
  return target + (hash?"#"+hash:"");
}
// Keep examples in the rendered passage, outside the heading index.
function fenceStart(line){
  const m=/^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
  return m && (m[1][0]==="~" || !m[2].includes("`")) ? m[1] : "";
}
function fenceEnd(line,marker){
  const m=/^ {0,3}(`+|~+)[ \t]*$/.exec(line);
  return m && m[1].startsWith(marker);
}
for(const [path,text] of Object.entries(D.docs)) {
  let fence="";
  const clean = text.split("\n").map(line=>{
    if(!fence) fence=fenceStart(line);
    else if(fenceEnd(line,fence)) fence="";
    return fence ? line.replace(/^#/," ") : line;
  }).join("\n");
  const heads = Array.from(clean.matchAll(/^(#{1,4}) (.+)$/gm));
  const seen = new Map();
  for(let i=0;i<heads.length;i++) {
    const h=heads[i], title=h[2].trim(), name=slug(title);
    const count=seen.get(name)||0; seen.set(name,count+1);
    const id=i===0?path:path+"#"+name+(count?"-"+count:"");
    const next=heads.slice(i+1).find(n=>n[1].length<=h[1].length);
    const body=text.slice(h.index+h[0].length,next?.index??text.length).trim();
    const links=new Set(Array.from(body.matchAll(/\]\(([^)]+)\)/g),m=>resolve(path,m[1])));
    sources.set(id,{id,title,body,path,links,group:group(path),depth:h[1].length});
  }
}
const nameOf = id => id?.startsWith("task:") ? items[id.slice(5)]?.title : sources.get(id)?.title;
function mdLink(path,link,label) {
  const id=resolve(path,link);
  if(sources.has(id)) return `<a href="#read" ${detail(id)}>${esc(label)}</a>`;
  if(!id) return esc(label);
  if(id.startsWith("https://"))return outside(id,label);
  const target=sourcePath(id), note=referenceLabel(target);
  const url=fileURL(id,target);
  const caption=note?[label,note,target||id].join(" · "):label;
  return url?outside(url,caption):esc(caption);
}
// Render a small Markdown subset. Treat all source HTML as literal text.
function inline(text,path) {
  let out="",last=0;
  for(const m of text.matchAll(/\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*|`([^`]+)`/g)) {
    out+=esc(text.slice(last,m.index));
    out+=m[1]?mdLink(path,m[2],m[1]):m[3]?`<b>${esc(m[3])}</b>`:`<code>${esc(m[4])}</code>`;
    last=m.index+m[0].length;
  }
  return out+esc(text.slice(last));
}
function prose(body,path) {
  const lines=body.split("\n");
  let html="";
  for(let i=0;i<lines.length;i++){
    let s=lines[i];
    if(!s.trim()) continue;
    const fence=fenceStart(s);
    if(fence){
      const block=[];
      while(++i<lines.length&&!fenceEnd(lines[i],fence)) block.push(lines[i]);
      html+=`<pre>${esc(block.join("\n"))}</pre>`;
    }else if(s.startsWith("|")){
      let rows=[];
      while(i<lines.length&&lines[i].startsWith("|")) {
        const row=lines[i++].slice(1,-1).split("|");
        if(row.every(c=>/^[- :]+$/.test(c)))continue;
        const cell=rows.length?"td":"th";
        rows.push("<tr>"+row.map(c=>`<${cell}>${inline(c.trim(),path)}</${cell}>`).join("")+"</tr>");
      }
      i--;html+=`<div class="table"><table>${rows.join("")}</table></div>`;
    }else if(/^#{1,4} /.test(s)) html+="<h3>"+inline(s.replace(/^#+ /,""),path)+"</h3>";
    else if(s.startsWith("> ")) html+="<blockquote>"+inline(s.slice(2),path)+"</blockquote>";
    else html+="<p>"+inline(s.replace(/^- /,"• "),path)+"</p>";
  }
  return '<div class="prose">'+html+"</div>";
}
function turnID(num) {
  return [...sources.values()].find(o=>o.path===D.record&&new RegExp("^Turn "+num+"( |$)").test(o.title))?.id || D.record;
}
function intro(title,sub,paused=false) {
  return `<div class="intro flex spread"><div><div class="kicker">${esc(sub)}</div><div class="flex"><h1>${esc(title)}</h1>${paused?'<span class="tag amber"><span class="dot"></span>Paused</span>':""}</div></div><div class="meta">Snapshot · ${esc(toDate(D.built))}<br>${icon("branch",13)} <span class="mono">${esc(D.branch||"local")} · ${esc(D.revision.slice(0,7)||"no Git history")}${D.dirty?" + local edits":""}</span></div></div>`;
}
const attention = {
  now: ["Decision needed", "amber"],
  later: ["Can wait", "purple"],
  info: ["For information", "blue"]
};
const checkTag = t => t.recheck ? tag("Check evidence","amber") : "";
function attentionPanel(){
  if(!P.decisions.length)return "";
  return `<section class="panel review">
    <div class="sectionhead"><h2>Operator decisions</h2></div>
    ${P.decisions.map(k=>`<button class="row brief-link" ${detail(task(k))}><span>
      ${checkTag(items[k])}<b>${esc(items[k].question)}</b><span class="sub">${esc(items[k].wait)}</span>
    </span>${chevron}</button>`).join("")}
  </section>`;
}
function orientation(t){
  const b=t.brief;
  const copy=(title,s)=>s?`<h3>${title}</h3><p>${esc(s)}</p>`:"";
  return `<div class="flex">${tag(...attention[b.kind])}</div>
    <h2 id="readerTitle">${esc(t.question||t.title)}</h2>
    ${b.kind!=="info"&&t.recheck?"<aside>Options are hidden until the evidence is reviewed.</aside>":`<aside>${esc(b.summary)}</aside>
    ${copy("Why we’re looking at this",b.context)}
    ${copy(b.kind==="info"?"What happened":"A concrete example",b.example)}
    ${copy(b.kind==="info"?"Where your experience could matter":"Where your judgment matters",b.judgment)}
    ${copy("Recommendation",b.recommendation)}
    ${copy("Alternative",b.alternative)}`}
    ${b.kind==="info"?copy("When to revisit",b.revisit):copy("If you leave this for now",t.wait)}`;
}
const P = D.plan;
const commitment = key => P.rows.find(r=>r.id===key);
const outcomeTag = r => tag(r.kind, r.stale.length?"amber":r.action?"blue":"green");
const reading = r => r.kind==="Monitor" || r.kind==="Open question" ? r.assessment : r.action;
function commitmentView(r){
  return `<div class="flex">${outcomeTag(r)}</div><h2 id="readerTitle">${esc(r.goal)}</h2>
    ${r.condition?`<h3>What needs to hold</h3><p>${esc(r.condition)}</p>`:""}
    ${Object.values(r.probes||{}).map(p=>{
      const f=P.facts[p.evidence];
      return `<h3>${esc(p.question)}</h3><p>${tag(p.status,p.status==="Answered"?"gray":"amber")}
        ${p.status==="Answered"?"":esc(p.check)}</p>${f?rel(f.source,"Finding",f.observed):""}`;
    }).join("")}
    <h3>Current assessment</h3><p>${esc(reading(r))}</p>
    ${r.kind==="Open question"?`<h3>Why this matters</h3><p>${esc(r.gap)}</p><h3>Suggested work</h3><p>${esc(r.action)}</p>`:""}
    <h3>When to revisit</h3><p>Revisit when ${esc(r.reopen)}</p>
    <h3>Sources behind this reading</h3>
    ${r.refs.map(id=>{
      const f=P.facts[id], label=f.status==="unchanged"?(r.intent===id?"Intent":"Observed"):"Recheck";
      return rel(f.source,label,f.observed);
    }).join("")}
    ${r.work?.length?`<h3>Related work</h3>${r.work.map(id=>rel(task(id),status(id))).join("")}`:""}
    <div class="footnote note">A source check compares text. An agent assesses what it means and what might be missing.</div>`;
}
function overview(){
  const record=P.facts[P.record];
  const incoming=P.reviews.length>0;
  const next=P.order.map(commitment);
  const other=P.outstanding.filter(k=>!P.decisions.includes(k));
  const due=P.decisions.length;
  return intro(P.milestone,"Personal project · Milestone review")+`
    <section class="panel summary"><div class="sectionhead"><h2>What changed</h2>
    ${tag(due?due+" decision"+(due===1?"":"s")+" due":"No recorded decision due",due?"amber":"gray")}
    <button class="link" ${detail(record.source)}>Evidence and limits ${icon("arrow")}</button></div>
    <p>${record.status==="unchanged"?inline(P.update,"NEXT.md"):"The progress record needs review."}</p></section>
    <div class="grid">
    <section class="panel"><div class="sectionhead"><h2>What we’re working toward</h2></div>
    ${P.rows.map(r=>`<button class="row brief-link" ${detail("goal:"+r.id)}><span>${outcomeTag(r)}<b>${esc(r.goal)}</b><span class="sub">${esc(reading(r))}</span></span>${chevron}</button>`).join("")}
    <div class="footnote note">Open a commitment for the sources and what would change the assessment.</div></section>
    <div class="stack">
    ${attentionPanel()}
    <section class="panel next"><div class="sectionhead"><h2>${incoming?"Check incoming evidence":"Suggested work for agents"}</h2></div>
    ${incoming?P.reviews.map(v=>`<p>${esc(v)}</p>`).join(""):next.map(r=>`<button class="row" ${detail("goal:"+r.id)}><span><b>${esc(r.action)}</b><span class="sub">${esc(r.kind==="Open question"?r.gap:r.goal)}</span></span>${chevron}</button>`).join("")||"<p>No action from the tracked commitments.</p>"}
    <div class="footnote flex spread"><button class="link" ${detail("NEXT.md")}>Full plan ${icon("arrow")}</button><a class="link" href="#history">History ${icon("arrow")}</a></div></section>
    <section class="panel"><div class="sectionhead"><h2>Other work</h2></div>
    ${other.map(k=>{
      const t=items[k];
      return `<button class="row brief-link" ${detail(task(k))}><span>
        ${t.brief?tag(...attention[t.brief.kind]):tag(status(k))}${checkTag(t)}
        <b>${esc(t.title)}</b><span class="sub">${esc(t.wait||status(k))}</span>
      </span>${chevron}</button>`;
    }).join("")||"<p>No other outstanding tasks.</p>"}
    </section></div></div>`;
}

function taskNote(t){
  if(t.evidence)return t.evidence;
  if(t.recheck)return "Check evidence · "+t.recheck.join(" ");
  if(!t.brief)return t.wait||t.finish;
  return attention[t.brief.kind][0]+" · "+t.brief.summary;
}
function taskLinks(t){
  const links=new Set([t.source,t.evidence].filter(Boolean));
  for(const f of t.checked_sources||[]){
    if(f.status==="missing or ambiguous"){
      links.delete(f.source);
      links.add(f.source.split("#")[0]);
    }else links.add(f.source);
  }
  return [...links];
}
const library = [
  ...P.rows.map(r=>({id:"goal:"+r.id,title:r.goal,group:"Commitments",depth:1,
    body:[reading(r),r.action,r.reopen,r.condition,...Object.values(r.probes||{}).map(p=>p.question)].join(" "),note:reading(r)})),
  ...Object.entries(items).map(([key,t])=>({id:task(key),title:t.title,group:"Work",state:status(key),
    body:[key,t.question,...Object.values(t.brief||{}),t.finish,t.wait,...taskLinks(t),...(t.recheck||[])].join(" "),note:taskNote(t)})),
  ...[...sources.values()].map(s=>({...s,note:[sourceLabel(s.path),s.path].filter(Boolean).join(" · ")}))
];
let category="All", query="";
function explore(){
  const cats=["All","Commitments","Work","Intent","Design","Experiments","Feedback","Records"];
  return intro("Explore","Personal instance")+`<section class="panel">
  <label class="searchbox">${icon("search",19)}<input id="find" type="search" autocomplete="off" placeholder="Find a task, decision, source or phrase" aria-label="Search this snapshot" value="${esc(query)}"></label>
  <div class="filters">${cats.map(c=>`<button data-filter="${c}">${c}</button>`).join("")}</div>
  <div id="total" aria-live="polite" class="muteline"></div><div id="results"></div></section>`;
}
function filter(){
  const term=query.trim().toLowerCase();
  const rows=library.filter(r=>(category==="All"||r.group===category||r.state===category)
    &&(!term||[r.id,r.title,r.body].some(s=>s.toLowerCase().includes(term)))
    &&(term||r.state||r.depth===1||r.path==="feedback/discussion-1.md"||r.id.includes("#operator-observability")));
  const selected=Object.hasOwn(tones,category)&&!["Experiments","Design","Feedback","Intent"].includes(category);
  document.querySelectorAll(".filters button").forEach(b=>b.setAttribute("aria-pressed",b.dataset.filter===category));
  $("total").innerHTML=`${rows.length} results ${selected?`${tag(category,tones[category])}<button class="link" data-filter="Work">Show all work</button>`:""}`;
  $("results").innerHTML=rows.map(r=>{
    const label=r.state||r.group;
    return `<button class="entry" ${detail(r.id)}>${tag(label,tones[label])}<span><b>${esc(r.title)}</b><span class="sub">${esc(r.note)}</span></span>${chevron}</button>`;
  }).join("")||'<p class="empty">No matching items. Try another phrase or category.</p>';
}
function referenceLabel(path,inside=false){
  if(!inside&&D.sourceStates?.[path]==="edited"&&path!=="NEXT.md")return "Local edits · Base file";
  return path?sourceLabel(path):D.sourceStates?"No revision link":"Revision unavailable";
}
function rel(id,label,name=nameOf(id)) {
  if(!id)return "";
  const inside=sources.has(id)||id.startsWith("task:")&&items[id.slice(5)];
  const external=id.startsWith("https://");
  const repositoryRef=!external&&!id.startsWith("task:");
  const local=repositoryRef?(sourcePath(id)?id:resolve("README.md",id)):"";
  const path=sourcePath(local);
  const note=local?referenceLabel(path,inside):"";
  const url=external?id:fileURL(local,path);
  // A description alone strands a reader when there is no link to inspect.
  const showPath=repositoryRef&&!inside&&name&&name!==id;
  const caption=`<span class="ref-name">${esc(name||id)}</span>`;
  const address=showPath?`<code class="ref-path">${esc(path||id)}</code>`:"";
  const body=`<span class="smallcode">${esc(label)}</span><span class="ref-copy">${caption}${address}</span>${note?tag(note):""}`;
  if(inside)return `<button class="rel" ${detail(id)}>${body}<span class="chev">${icon("chevron",15)}</span></button>`;
  if(!url)return `<span class="rel">${body}</span>`;
  return `<a class="rel" target="_blank" rel="noreferrer" href="${esc(url)}">${body}<span class="chev">${icon("out",15)}</span></a>`;
}
const stack=[];
function taskSources(t){
  const checked=t.checked_sources||[];
  const origin=t.source.startsWith("https://")?"Open original post":nameOf(t.source);
  const primary=checked.some(f=>f.source===t.source)?"":rel(t.source,"Source",origin);
  return primary+checked.map(({source,status})=>{
    if(status==="missing or ambiguous"){
      const file=source.split("#")[0];
      return sources.has(file)?rel(file,"Check file"): `<p>Unavailable · ${esc(source)}</p>`;
    }
    return rel(source,status==="changed"?"Changed":source===t.source?"Source":"Also check");
  }).join("");
}
function taskView(k){
  const t=items[k], state=status(k);
  const dependents=Object.keys(items).filter(key=>items[key].after?.includes(k));
  const result = t.evidence?.startsWith("https://")?"Open verification":nameOf(t.evidence);
  const technical=`<div class="flex">${tag(state,tones[state])}${W.proposed.includes(k)?tag("Proposed next","green"):""}<span class="mono">${esc(k)}</span></div>
  ${t.brief?`<h3>${esc(t.title)}</h3>`:`<h2 id="readerTitle">${esc(t.title)}</h2>`}
  ${t.wait?`<h3>What would unblock it?</h3><p>${esc(t.wait)}</p>`:""}
  <h3>Finish condition</h3><p>${esc(t.finish)}</p>
  `;
  const links=`${t.recheck?`<h3>What needs checking</h3>${t.recheck.map(r=>`<p>${esc(r)}</p>`).join("")}`:""}
  <h3>Follow the evidence</h3>${taskSources(t)}${rel(t.evidence,"Result",result)}
  ${t.after?.length||dependents.length?`<h3>Work connections</h3>
  ${(t.after||[]).map(id=>rel(task(id),"Needs",items[id].title+" · "+status(id))).join("")}
  ${dependents.map(id=>rel(task(id),"Enables")).join("")}`:""}
  <div class="footnote note">Source · ${fileURL("work.json")?outside(fileURL("work.json"),"Work queue at revision"):"Local work queue"}<br>Recorded evidence represents a reviewer’s judgment. Open the result to check its scope.</div>`;
  if(!t.brief)return technical+links;
  return orientation(t)+links+`<details><summary>Work status and finish condition</summary>${technical}</details>`;
}
function docView(o) {
  const label=sourceLabel(o.path), url=fileURL(o.id);
  const target=o.path==="NEXT.md"?"Saved handoff":label?"Base file":"GitHub";
  const linked=Object.entries(items).filter(([,t])=>taskLinks(t).some(s=>s===o.id||(o.id===o.path&&s.startsWith(o.path+"#"))));
  const backlinks=[...sources.values()].filter(s=>s.path!==o.path&&s.links.has(o.id)&&s.depth===1);
  const sections=o.id===o.path?[...sources.values()].filter(s=>s.path===o.path&&s.depth===2):[];
  return `${tag(o.group,tones[o.group])}<h2 id="readerTitle">${esc(o.title)}</h2>
  <div class="muteline">${esc(o.path)} ${label?tag(label,"gray"):""} ${url?outside(url,target):""}</div>
  ${o.id!==o.path?`<button class="link" ${detail(o.path)}>Read in context ${icon("arrow")}</button>`:""}
  ${linked.length?'<h3>Connected work</h3>'+linked.map(([k])=>rel(task(k),status(k))).join(""):""}
  ${sections.length?`<details><summary>Jump to a section (${sections.length})</summary>${sections.map(s=>rel(s.id,"Section")).join("")}</details>`:""}
  ${backlinks.length?`<details><summary>Referenced by ${backlinks.length} other documents</summary>${backlinks.map(s=>rel(s.id,s.group)).join("")}</details>`:""}
  <div class="footnote">${prose(o.body,o.path)}</div>`;
}
function show(id,back=false) {
  const d=$("reader");
  if(!back) {
    if(stack.length) stack[stack.length-1].scroll=d.scrollTop;
    stack.push({id,scroll:0});
  }
  if(id.startsWith("task:")&&items[id.slice(5)]) $("page").innerHTML=taskView(id.slice(5));
  else if(id.startsWith("goal:")&&commitment(id.slice(5))) $("page").innerHTML=commitmentView(commitment(id.slice(5)));
  else if(sources.has(id)) $("page").innerHTML=docView(sources.get(id));
  else $("page").innerHTML=`<h2 id="readerTitle">Source outside this view</h2>${rel(id,"Inspect")}`;
  $("back").textContent=stack.length>1?"← Back":"← Return";
  if(!d.open)d.showModal();
  d.scrollTop=stack.at(-1)?.scroll||0;
  $("back").focus({preventScroll:true});
}
$("back").onclick=()=>{stack.pop();if(stack.length)show(stack.at(-1).id,true);else $("reader").close()};
$("close").onclick=()=>$("reader").close();
$("reader").onclose=()=>{stack.length=0};
$("reader").onclick=e=>{if(e.clientX<$("reader").getBoundingClientRect().left)$("reader").close()};

const frames=D.history;
function summaryList(keys,frame) {
  return keys.map(key=>`<div class="delta"><span class="mono">${esc(key)}</span><span>${esc(frame.items[key]?.title||"")}</span></div>`).join("")||'<p class="note">None recorded</p>';
}
function compareTask(k,caption,prev,f){
  const a=prev.items[k], b=f.items[k];
  const fields={title:"Title",finish:"Finish condition",question:"Operator question",source:"Source",evidence:"Evidence",wait:"Wait",after:"Prerequisites"};
  const brief={kind:"When to ask",summary:"Summary",context:"Context",example:"Example",judgment:"Judgment",recommendation:"Recommendation",alternative:"Alternative",revisit:"When to revisit"};
  const label=esc(b?.title||a?.title);
  const changes=(labels,left,right)=>Object.entries(labels).map(([key,title])=>{
    const old=left?.[key], now=right?.[key];
    if(JSON.stringify(old)===JSON.stringify(now))return "";
    const value=v=>esc(key==="kind"?attention[v][0]:Array.isArray(v)?v.join(", "):v);
    return `<h4>${title}</h4>${old?`<div class="old"><b>Before</b> ${value(old)}</div>`:""}${now?`<div class="new"><b>After</b> ${value(now)}</div>`:""}`;
  }).join("");
  const values=changes(brief,a?.brief,b?.brief)+changes(fields,a,b);
  const current=items[k]?rel(task(k),"Current"):"";
  return `<details class="change"><summary>${tag(caption,"blue")}<span>${label}</span></summary>${values}${current}</details>`;
}
function upkeepView(){
  if(!D.upkeep.length)return "";
  const rows=D.upkeep.map(r=>`<tr>
    <td>${outside(repo+"/commit/"+r.revision,r.revision.slice(0,7))}</td>
    <td>${r.recordsOnly} of ${r.commits}</td><td>${r.handoff}</td><td>${r.state}</td>
    <td>${r.notes}</td><td>${r.total}</td></tr>`).join("");
  return `<details class="panel" style="margin:0 0 20px">
    <summary>Repository upkeep · Recent merges</summary>
    <div class="table"><table><thead><tr><th>Merge</th><th>Commits touching only records</th>
      <th>NEXT.md</th><th>State</th><th>Notes</th><th>All lines</th></tr></thead><tbody>${rows}</tbody></table></div>
    <p class="note">Newest first. Counts exclude empty commits and merges within the branch. Records include NEXT.md, state (project.json and work.json) and notes (iterations and the Discussion #1 log). The four line counts show additions plus deletions against the first parent. All lines includes other files too. These figures include useful evidence and decisions. They can’t tell us how much effort was wasted.</p>
  </details>`;
}
function historyView(){
  const selected=Number(location.hash.split("/")[1]);
  const i=Number.isInteger(selected)&&frames[selected]?selected:frames.length-1;
  const f=frames[i], prev=frames[i-1];
  let body="";
  if(f.project){
    body=`<section class="panel"><h2>Milestone plan</h2><p class="note">Saved wording at this point. Links open the current sources.</p>${prose(f.text,"NEXT.md")}</section>`;
  }else if(f.items){
    const prior=prev?.items && (f.interim ? prev.proposed : prev.waves[1]);
    const diff=[];
    if(prev?.items) {
      for(const k of new Set([...Object.keys(f.items),...Object.keys(prev.items)])){
        const a=prev.items[k], b=f.items[k];
        const old=a?status(k,prev):"Absent", now=b?status(k,f):"Removed";
        const changes=[];
        if(prior&&prior.includes(k)!==f.proposed.includes(k))
          changes.push(f.proposed.includes(k)?"Moved into proposal":"Deferred");
        if(old!==now)changes.push(old+" → "+now);
        else if(JSON.stringify(a)!==JSON.stringify(b))changes.push("Details changed");
        if(changes.length)diff.push([k,changes.join(" · ")]);
      }
    }
    body+=`<div class="historygrid">
      <div class="panel"><div class="kicker">${f.interim?"At the pause":prior?"Previous forecast · Wave 2":"Recorded work"}</div><h2>${prior?"Earlier plan":"This wave"}</h2>${summaryList(prior||f.scope,prior?prev:f)}</div>
      <div class="panel"><div class="kicker">${f.interim?"After intake":"At the pause"}</div><h2>Proposed next</h2>${summaryList(f.proposed,f)}</div>
      </div>
      <section class="panel"><div class="sectionhead"><h2>${prev?.items?"Changes in the queue":"First structured queue"}</h2><button class="link" ${detail(turnID(f.turn))}>Read the reasoning ${icon("arrow")}</button></div>
      <p class="note">${f.interim?"Updates received after the wave stopped.":prior?"The previous forecast assumed the first wave would succeed. Compare the projected second wave with the next proposal.":"Earlier proposals are preserved as text."} Links open today’s work details.</p>
      ${diff.map(([k,text])=>compareTask(k,text,prev,f)).join("")}
      <div class="footnote note">${f.ready.length} ready · ${f.waiting.length} waiting · ${f.done.length} with evidence</div></section>`;
  }else body=`<section class="panel"><h2>Before the structured queue</h2><p class="sub">This crank preserved a written proposal. Task states and forecast counts are unavailable.</p>${prose(f.text,"NEXT.md")}</section>`;
  const label=(f,j)=>f.project?(j===frames.length-1?"Current plan":"Plan · "+f.revision.slice(0,7)):"Crank "+f.turn;
  return intro("History","Personal instance")+upkeepView()+`<div class="historytabs">${frames.map((f,j)=>`<button data-frame="${j}" aria-pressed="${i===j}">${esc(label(f,j))}</button>`).join("")}</div>
  ${body}<div class="footnote flex spread">${f.project?"":`<button class="link" ${detail(turnID(f.turn))}>Crank ${f.turn} record ${icon("arrow")}</button>`}
  ${f.revision?outside(repo+"/blob/"+f.revision+"/NEXT.md","Saved proposal · "+f.revision.slice(0,7)):"Current checkout"}</div>
  <p class="note">${D.revision?"History uses the earliest available pause for each crank on this branch. A shallow checkout may omit earlier records.":"Git history unavailable. Only the current checkout is shown."}</p>`;
}
function render(){
  const route=location.hash.slice(1).split("/")[0]||"overview";
  if($("reader").open)$("reader").close();
  document.querySelectorAll("nav a").forEach(a=>{if(a.hash==="#"+route)a.setAttribute("aria-current","page");else a.removeAttribute("aria-current")});
  $("main").innerHTML=route==="history"?historyView():route==="explore"?explore():overview();
  if($("find")){filter();$("find").oninput=e=>{query=e.target.value;filter()}}
  window.scrollTo(0,0);
}
function search(){
  category="All";query="";
  if(location.hash!=="#explore")location.hash="explore";
  render();$("find").focus();
}
$("glass").innerHTML=icon("search",16);
$("search").onclick=search;
document.addEventListener("click",e=>{
  const el=e.target.closest("[data-open],[data-filter],[data-frame]");
  if(!el)return;
  e.preventDefault();
  if(el.dataset.open)show(el.dataset.open);
  else if(el.dataset.frame!==undefined)location.hash="history/"+el.dataset.frame;
  else {
    category=el.dataset.filter;
    if($("results"))filter();else {query="";location.hash="explore"}
  }
});
document.addEventListener("keydown",e=>{
  if(e.key==="/"&&!$("reader").open&&e.target.tagName!=="INPUT"&&!e.ctrlKey&&!e.metaKey){e.preventDefault();search()}
});
window.addEventListener("hashchange",()=>{const focus=$("find")===document.activeElement;render();if(focus&&$("find"))$("find").focus()});
$("foot").innerHTML=`<span>Read-only snapshot · ${Object.keys(D.discussion).length} reviewed discussion entries · No live polling</span><button class="link" ${detail("docs/design/observability.md")}>Sources and limits ${icon("arrow")}</button>`;
render();
