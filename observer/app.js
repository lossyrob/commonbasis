"use strict";
const $ = id => document.getElementById(id);
const D = JSON.parse($("data").textContent), W = D.now, items = W.items;
const repo = "https://github.com/lossyrob/simplex";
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
const fileURL = id => `${repo}/blob/${D.revision || "bootstrap/readme-alignment"}/${id}`;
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
  if(D.docs[target+"/README.md"]) target+="/README.md";
  return target + (hash?"#"+hash:"");
}
for(const [path,text] of Object.entries(D.docs)) {
  const clean = text.replace(/^```[\s\S]*?^```/gm,m=>m.replace(/^#/gm," "));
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
  return outside(id.startsWith("https://")?id:fileURL(id),label);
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
    if(s.startsWith("```")){
      const block=[];
      while(++i<lines.length&&!lines[i].startsWith("```")) block.push(lines[i]);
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
function events() {
  const id=turnID(W.turn);
  const body=id===D.record?"":sources.get(id)?.body||"";
  const after=body.split("### After the pause")[1]?.split("\n### ")[0] || "";
  return Array.from(after.matchAll(/^- \*\*(.+?)\*\* \[(.+?)\]\((.+?)\)\. (.+)$/gm),m=>
    ({type:m[1],title:m[2],id:resolve(D.record,m[3]),note:m[4]}));
}
const recent=events();
const eventIcons={Correction:["edit","amber"],Provisional:["science","purple"],Verified:["done","green"],Intent:["flag","blue"],Clarified:["talk","gray"]};
const eventRow = e => {
  const [glyph,color]=eventIcons[e.type]||["talk","gray"];
  return `<button class="event" ${detail(e.id)}><span class="symbol ${color}">${icon(glyph,16)}</span><span><b>${esc(e.title)}</b><span class="sub">${esc(e.note)}</span></span>${chevron}</button>`;
};
function intro(title,sub,paused=false) {
  return `<div class="intro flex spread"><div><div class="kicker">${esc(sub)}</div><div class="flex"><h1>${esc(title)}</h1>${paused?'<span class="tag amber"><span class="dot"></span>Paused</span>':""}</div></div><div class="meta">Snapshot · ${esc(toDate(D.built))}<br>${icon("branch",13)} <span class="mono">${esc(D.branch||"local")} · ${esc(D.revision.slice(0,7)||"no Git history")}${D.dirty?" + local edits":""}</span></div></div>`;
}
function stat(label,num,type,color,filter) {
  return `<button data-filter="${filter}"><span class="symbol ${color}">${icon(type,21)}</span><span><strong>${num}</strong><small>${label}</small></span><span class="chev">${icon("out",14)}</span></button>`;
}
const attention = {
  now: ["Decision needed", "amber"],
  later: ["Can wait", "purple"],
  info: ["For information", "blue"]
};
function row(key,i){
  return `<button class="row" ${detail(task(key))}><span class="number">${i+1}</span><b>${esc(items[key].title)}</b>${chevron}</button>`;
}
function attentionPanel(){
  const active=Object.keys(items).filter(k=>items[k].brief&&!W.done.includes(k));
  const urgent=active.filter(k=>items[k].brief.kind==="now");
  function entry(k){
    const t=items[k], brief=t.brief;
    return `<button class="row brief-link" ${detail(task(k))}><span>${tag(...attention[brief.kind])}<b>${esc(t.question||t.title)}</b><span class="sub">${esc(brief.summary)}</span></span>${chevron}</button>`;
  }
  return `<section class="panel review ${urgent.length?"":"quiet"}">
    <div class="sectionhead"><h2>Other decisions and findings</h2></div>
    ${urgent.length?"":'<p class="note">No additional decisions needed now.</p>'}
    ${Object.keys(attention).map(kind=>active.filter(k=>items[k].brief.kind===kind).map(entry).join("")).join("")}
  </section>`;
}
function orientation(t){
  const b=t.brief;
  const copy=(title,s)=>s?`<h3>${title}</h3><p>${esc(s)}</p>`:"";
  return `<div class="flex">${tag(...attention[b.kind])}</div>
    <h2 id="readerTitle">${esc(t.question||t.title)}</h2>
    <aside>${esc(b.summary)}</aside>
    ${copy("Why we’re looking at this",b.context)}
    ${copy(b.kind==="info"?"What happened":"A concrete example",b.example)}
    ${copy(b.kind==="info"?"Where your experience could matter":"Where your judgment matters",b.judgment)}
    ${copy("Recommendation",b.recommendation)}
    ${copy("Tradeoff",b.alternative)}
    ${copy(b.kind==="info"?"When to revisit":"If you leave this for now",b.revisit||t.wait)}`;
}
function overview() {
  const changes=recent.length?recent:W.scope.map(k=>({id:task(k),type:"Recorded",title:items[k].title,note:items[k].wait||"Evidence recorded"}));
  const proposals=W.reviews.length?`<p>Review incoming evidence first.</p>${W.reviews.map(r=>`<p class="sub">${esc(r)}</p>`).join("")}`:W.proposed.map((k,i)=>row(k,i)).join("")||"<p>No eligible work.</p>";
  return intro("Crank "+W.turn,"Personal instance",true)+`
  <section class="stats" aria-label="Work by status">
    ${stat("Ready now",W.ready.length,"ready","green","Ready")}
    ${stat("Conditional",W.waves.flat().length-W.ready.length,"conditional","purple","Conditional")}
    ${stat("Waiting",W.waiting.length,"waiting","amber","Waiting")}
    ${stat("Evidence recorded",W.done.length,"done","blue","Evidence recorded")}
  </section>
  <div class="grid">
    <section class="panel"><div class="sectionhead"><h2>${recent.length?"Since the pause":"This crank"}</h2><a class="link" href="#history">View history ${icon("arrow")}</a></div>
    <div class="timeline">${changes.map(eventRow).join("")}</div>
    <div class="footnote flex spread"><button class="link" ${detail(turnID(W.turn))}>Read the crank record ${icon("arrow")}</button><span class="note">${W.scope.length} of ${W.limit} slots used</span></div>
    </section>
    <div class="stack">
      <section class="panel next"><div class="sectionhead"><h2>Proposed next</h2>${tag("Crank "+(W.turn+1),"green")}</div>${W.proposed.length?'<p class="note">Work stays paused until you choose whether to run the proposed wave.</p>':""}${proposals}
      <div class="footnote flex spread"><button class="link" ${detail("NEXT.md")}>See the proposal ${icon("arrow")}</button><span class="note">${W.proposed.length||W.reviews.length?"Awaiting go-ahead":"No eligible work"}</span></div></section>
      ${attentionPanel()}
    </div>
  </div>
  <section class="panel forecast"><div class="sectionhead"><h2>Continuation forecast</h2><button class="link" ${detail(D.record+"#operator-checkpoint")}>How this works ${icon("arrow")}</button></div>
  <p class="sub">Up to ${W.width} tasks per wave if each succeeds. Assumes unchanged authority and no new evidence.${W.reviews.length?" Pending intake must be resolved first.":""}</p>
  <div class="waves">${W.waves.map((wave,i)=>`<div class="wave"><div class="wavehead"><i class="dot"></i>Wave ${i+1}${i===0&&W.proposed.length?" · Proposed":""}</div>${wave.map(k=>`<button ${detail(task(k))}>${esc(items[k].title)}${!W.ready.includes(k)?'<span class="sub">Conditional</span>':""}</button>`).join("")}</div>`).join("")||"No further wave can start."}</div>
  <div class="footnote"><button class="link" data-filter="Waiting">Still waiting after the forecast (${W.waiting.length}) ${icon("arrow")}</button></div></section>`;
}

const library = [
  ...Object.entries(items).map(([key,t])=>({id:task(key),title:t.title,group:"Work",state:status(key),
    body:[key,t.question,...Object.values(t.brief||{}),t.finish,t.wait,t.source,t.evidence].join(" "),note:t.brief?attention[t.brief.kind][0]+" · "+t.brief.summary:t.wait||t.finish})),
  ...[...sources.values()].map(s=>({...s,note:s.path}))
];
let category="All", query="";
function explore(){
  const cats=["All","Work","Intent","Design","Experiments","Feedback","Records"];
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
function rel(id,label,name=nameOf(id)) {
  if(!id)return "";
  const inside=sources.has(id)||id.startsWith("task:")&&items[id.slice(5)];
  const body=`<span class="smallcode">${esc(label)}</span>${esc(name||id)}<span class="chev">${icon(inside?"chevron":"out",15)}</span>`;
  if(inside)return `<button class="rel" ${detail(id)}>${body}</button>`;
  return `<a class="rel" target="_blank" rel="noreferrer" href="${esc(id.startsWith("https://")?id:fileURL(id))}">${body}</a>`;
}
const stack=[];
function taskView(k){
  const t=items[k], wave=W.waves.findIndex(w=>w.includes(k)), state=status(k);
  const dependents=Object.keys(items).filter(key=>items[key].after?.includes(k));
  const origin = t.source.startsWith("https://")?"Open original post":nameOf(t.source);
  const result = t.evidence?.startsWith("https://")?"Open verification":nameOf(t.evidence);
  const technical=`<div class="flex">${tag(state,tones[state])}${W.proposed.includes(k)?tag("Proposed next","green"):""}<span class="mono">${esc(k)}</span></div>
  ${t.brief?`<h3>${esc(t.title)}</h3>`:`<h2 id="readerTitle">${esc(t.title)}</h2>`}
  ${t.wait?`<h3>What would unblock it?</h3><p>${esc(t.wait)}</p>`:""}
  <h3>Finish condition</h3><p>${esc(t.finish)}</p>
  ${wave<0?"":`<h3>Why wave ${wave+1}?</h3><p>${W.ready.includes(k)?"Eligible now.":"A prerequisite still needs evidence."} The forecast takes up to ${W.width} eligible tasks in queue order. It assumes earlier waves succeed.</p>`}
  `;
  const links=`<h3>Follow the evidence</h3>${rel(t.source,"Source",origin)}${rel(t.evidence,"Result",result)}
  ${t.after?.length||dependents.length?`<h3>Work connections</h3>
  ${(t.after||[]).map(id=>rel(task(id),"Needs",items[id].title+" · "+status(id))).join("")}
  ${dependents.map(id=>rel(task(id),"Enables")).join("")}`:""}
  <div class="footnote note">Source · ${outside(fileURL("work.json"),"Work queue")}<br>Recorded evidence represents a reviewer’s judgment. Open the result to check its scope.</div>`;
  if(!t.brief)return technical+links;
  if(W.done.includes(k))return `<h2 id="readerTitle">${esc(t.title)}</h2>`+technical+links;
  return orientation(t)+links+`<details><summary>Work status and finish condition</summary>${technical}</details>`;
}
function docView(o) {
  const linked=Object.entries(items).filter(([k,t])=>[t.source,t.evidence].some(s=>s===o.id||(o.id===o.path&&s?.startsWith(o.path+"#"))));
  const backlinks=[...sources.values()].filter(s=>s.path!==o.path&&s.links.has(o.id)&&s.depth===1);
  const sections=o.id===o.path?[...sources.values()].filter(s=>s.path===o.path&&s.depth===2):[];
  return `${tag(o.group,tones[o.group])}<h2 id="readerTitle">${esc(o.title)}</h2>
  <div class="muteline">${esc(o.path)} ${outside(fileURL(o.id),D.dirty?"Base revision":"GitHub")}</div>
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
  const fields={brief:"Operator context",title:"Title",finish:"Finish condition",question:"Operator question",source:"Source",evidence:"Evidence",wait:"Wait",after:"Prerequisites"};
  const changes=Object.entries(fields).filter(([key])=>JSON.stringify(a?.[key])!==JSON.stringify(b?.[key]));
  const label=esc(b?.title||a?.title);
  const values=changes.map(([key,title])=>{
    const value=v=>esc(key==="brief"?attention[v.kind][0]+" · "+v.summary:Array.isArray(v)?v.join(", "):v);
    return `<h4>${title}</h4>${a?.[key]?`<div class="old"><b>Before</b> ${value(a[key])}</div>`:""}${b?.[key]?`<div class="new"><b>After</b> ${value(b[key])}</div>`:""}`;
  }).join("");
  const current=items[k]?rel(task(k),"Current"):"";
  return `<details class="change"><summary>${tag(caption,"blue")}<span>${label}</span></summary>${values}${current}</details>`;
}
function historyView(){
  const selected=Number(location.hash.split("/")[1]);
  const i=Number.isInteger(selected)&&frames[selected]?selected:frames.length-1;
  const f=frames[i], prev=frames[i-1];
  let body="";
  if(f.items){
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
  return intro("History","Personal instance")+`<div class="historytabs">${frames.map((f,j)=>`<button data-frame="${j}" aria-pressed="${i===j}">${f.interim?"Latest intake":"Crank "+f.turn}</button>`).join("")}</div>
  ${body}<div class="footnote flex spread"><button class="link" ${detail(turnID(f.turn))}>Crank ${f.turn} record ${icon("arrow")}</button>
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
