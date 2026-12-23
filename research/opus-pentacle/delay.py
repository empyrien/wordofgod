"""Close read of the different units, and distance to the period and tree words.

Positions for near words count digit-preserving tokens on the same continuous
text. The minute and initial formula search tests only alphabetic spans.
"""
from collections import Counter,defaultdict
from bisect import bisect_right
from pathlib import Path
import argparse
import re

from minute_letters import FORM,point
from minute import GH,LESS
from waw import parts,tokenize,inclusion
from same import save

UNITS="دقيقه ثانيه تاسعه ان اني ساعت ساعه لحظه".split()
HOUR=re.compile(FORM+"("+"|".join(UNITS)+")صبر")
PERIOD=re.compile("(?:1270|هزارودويستوهفتاد|الف(?:و)?مائتين(?:و)?سبعين|الفومائتانوسبعون|الفومايتينوسبعين)")
QURAN=re.compile("[وفب]?(?:ال)?قران")
MARGIN="صبر"


def analyse(block):
    w=[r[2].replace("ة","ه") for r in block]
    s="".join(w)
    if "تسع" not in s or "عشر" not in s:
        return
    offsets=[0]
    for v in w:
        offsets.append(offsets[-1]+len(v))
    pos=lambda k:bisect_right(offsets,k)-1
    times=defaultdict(set)
    for m in PERIOD.finditer(s):
        times["1270"].add(pos(m.start()))
    for i,z in enumerate(w):
        for pat,tag in ((QURAN,"quran"),(GH,"long"),(LESS,"short")):
            if pat.fullmatch(z):
                times[tag].add(i)
    for m in re.finditer(FORM,s):
        a,b=m.span()
        i=pos(a)
        j=pos(b-1)
        unit=s[b:offsets[j+1]] if b<offsets[j+1] else w[j+1] if j+1<len(w) else ""
        exact=i>=0 and offsets[i]==a and (offsets[j+1]==b or s[a:offsets[j+1]]==FORM+"دقيقه")
        r=HOUR.match(s,a)
        k=pos(r.end()-1) if r else None
        boundaries=bool(r and offsets[i]==a and offsets[k+1]==r.end())
        after=j+1 if b<offsets[j+1] else j+2
        following=w[after] if after<len(w) else ""
        next_word=bool(following==MARGIN)
        extra_left=0
        while a>=3*(extra_left+1) and s[a-3*(extra_left+1):a-3*extra_left]=="تسع":
            extra_left+=1
        extra_right=0
        while s[b+3*extra_right:b+3*(extra_right+1)]=="عشر":
            extra_right+=1
        main=[point(block[i]),int(exact),unit,following,int(next_word),r.group(1) if r else "",
              int(boundaries),int(a>offsets[i] or b!=offsets[j+1]),extra_left,extra_right,
              s[max(0,a-6):a],s[b:b+12]]
        closest=[]
        for typ in ("1270","quran","long","short"):
            hits=sorted(times[typ],key=lambda n:(abs(n-i),n))
            first=hits[0] if hits else None
            closest.append([typ,len(hits),sum(abs(h-i)<=1000 for h in hits),
                            first-i if hits else "",point(block[first]) if hits else ""])
        yield main,closest


def check():
    def trial(z):
        return list(analyse(list(tokenize([(1,z)],digits=True))))
    good=trial("غرس ۱۲۷۰ "+FORM+" تاسعة صبر "+FORM+" اني صبر قرآن")
    assert len(good)==2 and good[0][0][6]==1 and good[0][1][0][3]==-1
    assert good[1][1][1][3]==3 and good[0][1][3][-1]=="1.1"
    assert not trial("تسع عشر دقيقه صبر")
    assert not trial("تسع تسع 1 عشر عشر دقيقه صبر")
    wrong=trial("و"+FORM+"دقيقهصبركن")
    assert wrong[0][0][5]=="دقيقه" and not wrong[0][0][6]
    assert trial("تسع"+FORM+"عشر")[0][0][8:10]==[1,1]
    assert trial(FORM+" قدر صبر")[0][0][4]==1
    assert trial(FORM+" دقيقه صبر")[0][0][6]==1
    assert trial("هزار و دويست و هفتادرسيد "+FORM)[0][1][0][2]==1


def run(base,dest):
    dest.mkdir(exist_ok=True,parents=True)
    found=[]
    times=[]
    frequency=Counter()
    for pin,fam,paras in inclusion.readings(base):
        for b in parts(tokenize(paras,digits=True),True):
            for row,close in analyse(b):
                found.append([pin,fam,*row])
                for near in close:
                    times.append([pin,fam,row[0],row[1],*near])
                frequency[pin[:2],row[2],row[1],row[6]]+=1
    save(dest,"delay.csv","pin family place strict unit following before_wait unit_if_wait bounded joined repeats_before repeats_after left right",found)
    save(dest,"delay-intervals.csv","pin family place strict marker total near distance closest",times)
    save(dest,"delay-units.csv","panel unit strict wait count",
         [[*k,c] for k,c in sorted(frequency.items())])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("sources",type=Path,nargs="?")
    p.add_argument("dest",type=Path,nargs="?")
    arg=p.parse_args()
    check()
    if arg.sources:
        run(arg.sources,arg.dest)
