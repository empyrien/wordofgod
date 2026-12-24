"""Test the unchanged control and unaltered source against a second digital transcription."""
from pathlib import Path
from itertools import accumulate
import sys

from after import HERE,save,readzip,listnums,h,string
from return_select import groups,Book
from join_editions import unescape,re,forms

URL="https://oceanoflights.org/bahaullah-pub05-085-ar/"
DIGEST="2edcd47cbab50a8a82e97f8abc03dee35b92f3f1c7c1c58a3e45654ef5357ded"


def compare(raw,editions,base,out):
    pi=next(b for r,b in groups(raw) if r["code"]=="BH03348-3")
    page=(editions/"zay.html").read_text(encoding="utf8")
    i=page.index("فاعلم ان الزآء")
    w=forms(unescape(re.sub('<[^>]*>',' ',page[i:page.index('</div>',i)])))
    if h(string(w))!=DIGEST:
        raise ValueError(f"{URL} changed. Compare manually before using it.")
    other=Book({"target":"BH03348","code":"alt"},w,w)
    u,z=["".join(a.v[0])[:135] for a in (pi,other)]
    diff=[(j,x,y) for j,(x,y)in enumerate(zip(u,z),1)if x!=y]
    assert diff==[(112,"ح","ج"),(113,"ك","ل")]
    assert pi.b["letter"][0][33]==other.b["letter"][0][32]==135
    path=next(t for t in readzip(base/"land-return/paths.csv.gz")if t["path"]=="3521")
    results=[]
    for arm,k in (("actual","steps"),("rival","rival_steps")):
        dx=listnums(path[k])
        p,_,s,_=pi.read("letter",dx)
        q,_,t,_=other.read("letter",dx)
        assert t==s==17
        for j,(a,b,at) in enumerate(zip(p,q,accumulate(dx)),1):
            same=pi.v[0][a-1]==other.v[0][b-1]
            results.append(dict(arm=arm,step=j,position=at,pi=a,other=b,agrees=int(same),
                                pi_word="" if same else pi.w[0][a-1],
                                other_word="" if same else other.w[0][b-1]))
    save(out,results)


if __name__=="__main__":
    compare(*map(Path,sys.argv[1:]))
