"""Render the offline companion from the same first transcription and key.
python3 -B vertical_reader.py DATA_DIR OUT.html
"""
import csv
import hashlib
import json
import sys
from pathlib import Path


def rows(folder, table):
    with (folder/('vertical-'+table+'.csv')).open() as f:
        return list(csv.DictReader(f))


def export(folder):
    source = {r['image']:r['source'] for r in rows(folder,'sources')}
    lead = [r for r in rows(folder,'letters') if r['reader']=='lead']
    lang = {r['tag']:r for r in rows(folder,'language') if r['arm']=='vertical-lead'}
    observed = {r['code']:r for r in rows(folder,'faces') if r['reader']=='lead' and r['part']=='all'}
    def column(q):
        return [''.join(lead[int(n)-1][q['col']].split()).replace('؟','?') for n in q['order'].split()]
    streams = {}
    for row in rows(folder,'key'):
        k = row['code']
        words = column(row)
        text = ''.join(words)
        assert hashlib.sha256(text.encode()).hexdigest()==row['sha256']
        streams[k] = dict(f=words,p=lang[k]['full_p'],q=observed[k]['seam_p'],
                          label={'pairs':'Pairs exchanged','reverse':'Backwards',
                                 'local':'Shuffled on each side','top':'Top to bottom'}[row['rule']])
    assert streams['D']['f'][22:25]==['د','خل','مكه']
    assert streams['H']['f'][22:25]==['رفعت','زيدا','لانه']
    return (PAGE.replace('@@READINGS@@',json.dumps(streams,ensure_ascii=False).replace('<',r'\u003c'))
                .replace('@@F15A@@',source['eye-unwan-31-1780.jpg'])
                .replace('@@F15B@@',source['eye-unwan-32-1780.jpg']))


PAGE = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Read down the page · A study in two directions</title>
<style>
:root{color-scheme:light dark;--ground:#fcfaf3;--paper:#fffef9;--rule:#dcd5c1;--ink:#232f2c;--low:#5d655f;--red:#943e1d;--tint:#f9e7d3;--jade:#195344}
@media(prefers-color-scheme:dark){:root{--ground:#17211f;--paper:#1e2c28;--rule:#475650;--ink:#f8f1de;--low:#bac6bd;--red:#ffb985;--tint:#4d3424;--jade:#b2e5d4}}
*{box-sizing:border-box}
body{background:var(--ground);color:var(--ink);margin:0 auto;max-width:60rem;padding:clamp(16px,5vw,64px);font:17px/1.55 Georgia,serif}
h1,h2,p{margin:0}h1{font-size:clamp(2.2rem,6.6vw,4.8rem);line-height:1.05;font-weight:400;letter-spacing:-.035em}h2{font-size:clamp(1.45rem,4.5vw,2.25rem);font-weight:400;line-height:1.1}
header,section,footer{display:grid;gap:1rem}header,section{margin-bottom:2rem}
p{max-width:43rem}p.lead{font-size:1.14em;max-width:40rem}a{color:var(--jade);text-decoration-thickness:1px;text-underline-offset:3px}
.label,figcaption,button,footer,small,select,label,.rule{font-family:ui-sans-serif,system-ui,sans-serif}
.label{font-size:.72rem;font-weight:650;text-transform:uppercase;letter-spacing:.13em;color:var(--red)}
figure{margin:0;display:grid;gap:.8rem}.paper{background:var(--paper);border-block:1px solid var(--rule);padding:clamp(12px,3vw,30px)}
.sample{display:grid;grid-template-columns:1fr 1fr;justify-items:center;align-items:center;gap:.45rem;text-align:center}
.sample :lang(ar){font-size:clamp(1.9rem,5.3vw,3rem);line-height:1.6}
:lang(ar){font-family:'Geeza Pro','Noto Naskh Arabic',serif;font-weight:400}
.sample b{color:var(--red);font-weight:400;border-block-end:2px solid currentColor}
.trim .base{opacity:.14}.base{transition:opacity .25s}
[lang=ar]{overflow-wrap:anywhere}
.down{color:var(--red)}.rule{font-size:.83rem;color:var(--low);max-width:36rem}
.read{padding-top:1rem;margin-top:1rem;border-top:1px solid var(--rule);text-align:center;color:var(--red)}
.read [lang=ar]{font-size:clamp(2.3rem,5.6vw,3rem)}
.read .rule{margin:auto}figcaption,small,footer{font-size:.88rem;color:var(--low)}
.toolbar,.answers,.reveal{display:flex;flex-wrap:wrap;align-items:center;gap:.6rem}details>summary{color:var(--jade);cursor:pointer}
button,select{appearance:auto;border:1px solid var(--rule);background:var(--paper);color:var(--ink);min-height:44px;min-width:44px;padding:.45rem .9rem;font-size:1rem;border-radius:5px;cursor:pointer}
button:hover{background:var(--tint)}button[aria-pressed="true"]{background:var(--ink);border-color:var(--ink);color:var(--paper);text-decoration:underline;text-underline-offset:5px}
button:focus-visible,select:focus-visible,input:focus-visible{outline:3px solid var(--red);outline-offset:3px}
.choices{display:grid;gap:.8rem}#text{font-size:clamp(1.6rem,3.7vw,2rem);line-height:1.95;min-height:4em;unicode-bidi:isolate}
#text .seg{display:inline-block;margin:.06em .04em;border-block-end:1px solid var(--red);padding:0 .15em}
input{accent-color:var(--jade);width:1rem;height:1rem;vertical-align:middle}
label{font-size:.93rem;display:flex;gap:.45rem;align-items:center;min-height:42px}
.result{color:var(--jade);display:grid;gap:.6rem}
.result[hidden]{display:none}.result [lang=ar]{font-size:1.65rem}
footer{border-top:1px solid var(--rule);padding-top:1rem}
@media(max-width:480px){body{font-size:16px}.rule{font-size:.78rem}button{padding:.4rem .65rem}select{max-width:100%}}
@media(prefers-reduced-motion:reduce){.base{transition:none}}
</style>
</head>
<body>
<header>
<div class="label">Word of God &nbsp; / &nbsp; Reading experiments</div>
<h1>Read down the page</h1>
<p class="lead">Three lines of Arabic law can also tell you where a traveller went. The clue is in the ink.</p>
<p>This is a historical test case from Ibn al-Muqriʾ’s <i>ʿUnwān al-sharaf</i>. Its second readings were already known. We use them to check a method for studying the Bahá’í Writings.</p>
</header>
<section>
<h2>Where did he go?</h2>
<div class="toolbar"><button id="fade" aria-pressed="false">Dim the black letters</button><a href="@@F15B@@">See the original page</a></div>
<figure>
<div class="paper" id="example">
<div class="sample">
<span class="label">From the line</span><span class="label">Read down ↓</span>
<span lang="ar" dir="rtl"><span class="base">زا</span><b>د</b></span><span class="down" lang="ar" dir="rtl">د</span>
<span lang="ar" dir="rtl"><span class="base">مد</span><b>خل</b></span><span class="down" lang="ar" dir="rtl">خل</span>
<span lang="ar" dir="rtl"><b>مكه</b></span><span class="down" lang="ar" dir="rtl">مكه</span>
</div>
<div class="read"><div lang="ar" dir="rtl">دخل مكه</div><p class="rule">He entered Mecca.</p></div>
</div>
<figcaption>Leaf 15b, lines 6–8. These are excerpts. The first two coloured pieces make a verb across a line break. The third is a whole place name.</figcaption>
</figure>
<p>The next lines place the traveller among his troops, in a state of pilgrimage and reciting the pilgrim’s response. That continuation gives us a way to test the reading beyond the first two words.</p>
</section>
<section>
<div class="label">The blind test</div>
<h2>Which order makes sense?</h2>
<p>Every choice in a group contains the same 34 pieces. Both judges saw the letters run together, including the first reader’s errors. Try choosing an order before revealing it.</p>
<div class="choices">
<div class="toolbar"><label for="group">Group <select id="group"><option value="ABCD">A – D</option><option value="EFGH">E – H</option></select></label><div class="answers" id="choices" role="group" aria-label="Order"></div></div>
<div id="text" lang="ar" dir="rtl" class="paper"></div>
<div class="toolbar"><label><input id="split" type="checkbox"> Show each piece</label><button id="answer" aria-expanded="false" aria-controls="detail">Reveal this order</button></div>
<div id="detail" class="result" aria-live="polite" hidden><strong id="label"></strong><div id="arabic" lang="ar" dir="rtl"></div><p id="explain"></p><p class="rule" id="scores"></p></div>
</div>
<details><summary>Why two different scores?</summary>
<p>Mixing individual letters destroys the ordinary words inside the pieces. All six wrong orders look impressive against that weak comparison. Keeping every piece intact and shuffling only its position asks a harder question about the new connections. The two judges chose both genuine orders. Only the grammar passage cleared the stricter statistical test.</p></details>
</section>
<footer>
<p>The judges were fresh AI sessions with the key and sources concealed. They were told neither group was guaranteed to have a readable answer. The two subjects were already known to the investigator. In 34 comparison pages from two Bahá’í manuscripts we saw no matching four-strip layout.</p>
<div><a href="@@F15A@@">Princeton 15a</a> · <a href="@@F15B@@">15b</a> · <a href="https://ar.wikisource.org/wiki/ملف:عنوان_الشرف_الوافي.pdf">Printed edition, pp. 21–22</a> · <a href="https://github.com/empyrien/wordofgod/blob/codex/reading-transitions/research/formula-readings/vertical.md">Experiment record</a></div>
</footer>
<script>
const readings=@@READINGS@@;
const byId=id=>document.getElementById(id);
const menu=byId("group"),text=byId("text"),cut=byId("split"),detail=byId("detail"),answer=byId("answer");
let current="A";
byId("fade").addEventListener("click",event=>{
 const dim=byId("example").classList.toggle("trim");
 event.currentTarget.setAttribute("aria-pressed",String(dim));
 event.currentTarget.textContent=dim?"Restore the full words":"Dim the black letters";
});
function showText(){
 text.replaceChildren();
 const list=readings[current].f;
 if(!cut.checked){text.textContent=list.join("");return;}
 list.forEach(f=>{const item=document.createElement("span");item.className="seg";item.textContent=f;text.append(item);});
}
function choose(k){
 current=k;
 for(const b of byId("choices").children)b.setAttribute("aria-pressed",String(b.textContent===k));
 showText();
 detail.hidden=true;answer.setAttribute("aria-expanded","false");answer.textContent="Reveal this order";
}
function loadGroup(){
 byId("choices").replaceChildren();
 for(const k of menu.value){const b=document.createElement("button");b.textContent=k;b.addEventListener("click",()=>choose(k));byId("choices").append(b);}
 choose(menu.value[0]);
}
answer.addEventListener("click",()=>{
 const r=readings[current],actual=current==="D"||current==="H";
 detail.hidden=!detail.hidden;answer.setAttribute("aria-expanded",String(!detail.hidden));
 answer.textContent=detail.hidden?"Reveal this order":"Hide the answer";
 byId("label").textContent=current+" · "+r.label+" · "+(actual?"Chosen by both judges":"Neither judge chose it");
 byId("arabic").textContent=current==="D"?"بما يحتاج اليه ثم دخل مكه في عساكره محرما ملبيا":current==="H"?"من ذلك كان زيد قايما رفعت زيدا لانه اسم كان":"";
 byId("explain").textContent=current==="D"?"The ships carried what he needed. He then entered Mecca with his troops. The first transcription includes an extra alif in the earlier word for sea.":current==="H"?"The text explains why Zayd takes the nominative case in “Zayd was standing.” The list of verbs continues into a worked example.":"The fragments still contain Arabic words. Their order no longer carries the sustained account or explanation.";
 byId("scores").textContent="Compared with shuffled letters, p = "+Number(r.p).toFixed(5)+". With intact pieces and only new connections scored, p = "+Number(r.q).toFixed(5)+". The second test required p ≤ 0.025.";
});
cut.addEventListener("change",showText);
menu.addEventListener("change",loadGroup);
loadGroup();
</script>
</body></html>'''


if __name__ == '__main__':
    Path(sys.argv[2]).write_text(export(Path(sys.argv[1]))+'\n')
