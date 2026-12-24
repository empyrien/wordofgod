"""Check adjacent occurrences of the Persian pronoun within inventory paragraphs."""
from pathlib import Path
from collections import Counter
import sys
from after import HERE, inv, h, string, save

PROMPT="""These five short excerpts are quoted Persian historical prose. Act as a critical reader of Persian. Assess the two adjacent occurrences of خود in each. Do they have separate syntactic functions? Can they plausibly be intentional? Identify any case you would flag for a manuscript check. Do not silently correct any text. Do not infer which wording a manuscript gives. Explain in English, with a short gloss or parsing per item. Use no tools, other material or outside sources. Keep under 310 words.
"""


def make(raw,out,private):
    counts=Counter()
    cases=[]
    for line in (raw/"forms.tsv").open():
        if not line.startswith(("BH","BB")):continue
        pin,par,*words=line.rstrip().split("\t")
        v=[inv.normalize(w)for w in words]
        for j,r in enumerate(v):
            if r!="خود":continue
            counts[pin[:2],"word"]+=1
            if j and v[j-1]=="خود":
                counts[pin[:2],"twice"]+=1
                start=max(0,j-10)
                context=string(words[start:j+11])
                cases.append((dict(source=pin,paragraph=par,first=j,from_word=start+1,
                                   digest=h(context),item=""),context))
    out.mkdir();private.mkdir(mode=0o700)
    save(out/"counts.csv",[dict(group=k,tokens=counts[k,"word"],pairs=counts[k,"twice"])
                        for k in ("BB","BH")])
    a=sorted([r for r in cases if r[0]["source"].startswith("BB")],
             key=lambda z:h("double-pronoun/"+z[0]["digest"]))
    assert len(a)==5
    buf=PROMPT
    for i,(r,words)in enumerate(a,1):
        buf+=f"\n{i}. {words}\n"
        r["item"]=i
    (out/"instructions.txt").write_text(PROMPT)
    (private/"violet.txt").write_text(buf)
    save(out/"contexts.csv",[r for r,z in sorted(cases,key=lambda a:(a[0]["source"],
            int(a[0]["paragraph"]),a[0]["first"]))])
    save(out/"packets.csv",[dict(reader="violet",items=len(a),digest=h(buf))])


if __name__=="__main__":
    make(*map(Path,sys.argv[1:]))
