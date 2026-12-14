"use strict";
const one = s => document.querySelector(s);
const modes = Array.from(document.querySelectorAll("button[data-mode]"));
const byLetter = Object.fromEntries(Array.from("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", (l,i)=>[l,(i%9+1)*10**Math.floor(i/9)]));
Object.assign(byLetter,{"ء":1,"ة":5,"پ":2,"چ":3,"ژ":7,"گ":20,"ؤ":6,"ئ":10});
const fmt = n => n.toLocaleString("en-US");
function cell(row,content,ar){
  const td=row.insertCell();
  if(ar)td.lang="ar";
  td.textContent=content;
  return td;
}
function reader(data){
  let mode="rank";
  function render(){
    byLetter["ء"]=one("#hamza").checked?0:1;
    const col=mode==="rank"?6:mode==="ten"?5:+one("#slot").value;
    const q=one("#find").value.trim().replaceAll("ی","ي").replaceAll("ک","ك").replace(/[أإآ]/g,"ا").replace(/[۰-۹]/g,s=>String(s.charCodeAt(0)-1776));
    const entries=data.map(row=>{
      const form=row[col],digits=Array.from(form,c=>byLetter[c]);
      return {row,form,digits,sum:digits.reduce((a,b)=>a+b,0)};
    });
    if(entries.some(e=>!Number.isFinite(e.sum)))throw new Error("Unknown letter");
    let show=entries;
    if(mode==="rank" || (mode==="all" && one("#sort").value==="value"))entries.sort((a,b)=>b.sum-a.sum||a.row[0]-b.row[0]);
    if(mode==="all")show=entries.filter(e=>!q||e.form.includes(q)||String(e.sum)===q);
    if(mode==="rank")show=entries.slice(0,3);
    if(mode==="ten")show=entries.filter(e=>e.sum===10);
    modes.forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.mode===mode)));
    one(".extra").hidden=mode!=="all";
    one("#hint").textContent=mode==="rank"?
      "The first two values are unique. The third highest is "+fmt(entries[2].sum)+".":
      mode==="ten"? (show.length===2?
      "Only love and affection total ten in the noun position.":
      "Three nouns now total ten. The change is in the last letter of entry 338."):
      show.length+" of 361 entries · "+one("#slot").selectedOptions[0].text+" · standalone hamza counts as "+byLetter["ء"]+".";
    const body=document.createElement("tbody");
    body.id="values";
    for(const item of show){
      const tr=body.insertRow(),link=document.createElement("a");
      link.textContent=item.row[0];link.href="https://portlandiator.github.io/PI_browser/?id=BB00016&paragraph="+item.row[3]+"&lang=original";
      link.setAttribute("aria-label","Entry "+item.row[0]+", open paragraph "+item.row[3]);
      tr.insertCell().append(link);
      cell(tr,item.form,true);cell(tr,item.digits.map(fmt).join(" + "));cell(tr,fmt(item.sum));
    }
    one("#values").replaceWith(body);
    one(".table-wrap").scrollTop=0;
  }
  modes.forEach(b=>b.addEventListener("click",()=>{mode=b.dataset.mode;render()}));
  for(const k of ["#slot","#sort","#find","#hamza"])one(k).addEventListener("input",render);
  render();
}
fetch("../research/two-names/names.csv").then(res=>{
  if(!res.ok)throw new Error("Source unavailable");
  return res.text();
}).then(text=>{
  // All fields are normalized Arabic letters or integers, with no quoted commas.
  const data=text.trim().split(/\r?\n/).slice(1).map(line=>line.split(","));
  if(data.length!==361||data.some((r,i)=>+r[0]!==i+1||r.length!==9))throw new Error("Incomplete source");
  reader(data);
}).catch(()=>{
  document.querySelectorAll(".controls").forEach(el=>{el.hidden=true});
  one("#hint").textContent="The full table could not load. The first three values appear below. Download the CSV for all entries.";
});
