"""Test the paired-expression hypothesis in epithet-plan.md, not hidden prose.

Run from this folder with two arguments, the ignored work folder and a
new output folder. Keep the detailed contexts local. See epithet.md.
"""
from collections import Counter, defaultdict, namedtuple
from itertools import groupby,product
from pathlib import Path
import argparse
import json
import re

from transfer import chunks,text_units
from orders import mark_list,txt,other_texts
import precedents as p
from mim import normalize

BASE="بهاء جلال جمال عظمة نور رحمة كلمات كمال اسماء عزة مشية علم قدرة قول مسائل شرف سلطان ملك علاء".split()
NOUN={6:"سعة",7:"تمام",9:"كبر",11:"قدم",12:"نفاذ",13:"استطالة",14:"رضاء رضا",15:"حب",17:"دوام",18:"فخر"}
DESCRIPTION={6:"الواسعة",7:"التامة",9:"الاكبر",11:"الاقدم",12:"الانفذ",13:"المستطيلة",14:"الرضي",15:"الحبيبة",17:"الادوم",18:"الافخر"}
DISTANCE=30
OPEN={"BB00011","BB00678"}
Group=namedtuple("Group","name positions")
Data=namedtuple("Data","key words locations")
STEMS=("month","alternative","adjective")


def build():
    """Positive = calendar name. Negative = suggested replacement."""
    assert len(BASE)==19 and set(DESCRIPTION)==set(NOUN)
    forms=defaultdict(set)
    more=defaultdict(set)
    def prefix(y):
        for a,b in product(("","و","ف"),("","ب","ل","ك")):
            yield a+b+(y[1:] if b=="ل" and y.startswith("ال") else y)
    def noun(n,w):
        bare=w[:-1]+"ت" if w.endswith("ة") else w
        varied={bare,bare.replace("ء","ئ"),bare.replace("ء","ؤ")}
        shapes={w,"ال"+w}|{a+b for a in varied for b in "يكه"}
        for item in shapes:
            for raw in prefix(item):
                forms[raw].add(n)
    for n,w in enumerate(BASE,1):
        noun(n,w)
    noun(11,"مشيئة")
    noun(15,"مسايل")
    noun(15,"مساءل")
    for n,items in NOUN.items():
        for lexeme in items.split():
            noun(-n,lexeme)
        for form in prefix(DESCRIPTION[n]):
            more[form].add(-n)
    joint={w:forms.get(w,set())|more.get(w,set()) for w in forms.keys()|more.keys()}
    failed={k:sorted(v) for k,v in sorted(joint.items()) if len(v)>1}
    tables=[{w:next(iter(v)) for w,v in t.items() if len(v)==1} for t in (forms,joint)]
    return tables,failed


def candidates(tags):
    seq=[]
    prev=-100
    for j,x in tags:
        if not x:
            continue
        if j>prev+DISTANCE and seq:
            yield seq
            seq=[]
        if seq and seq[-1].name==x:
            seq[-1].positions.append(j)
        else:
            seq.append(Group(x,[j]))
        prev=j
    if seq:
        yield seq


def outcomes(seq):
    """All two flanks one month short of each other in either direction."""
    for a,first in enumerate(seq):
        if first.name<=0:
            continue
        for b in range(a+1,min(len(seq),a+4)):
            last=seq[b]
            if last.name<=0 or abs(last.name-first.name)!=2:
                continue
            slot=(first.name+last.name)//2
            direction=slot-first.name
            # Month zero, alternative -1 and month twenty cannot be anchors.
            left=bool(a and first.name-direction>=1 and seq[a-1].name==first.name-direction)
            right=bool(b+1<len(seq) and last.name+direction>=1 and seq[b+1].name==last.name+direction)
            mid=tuple(r.name for r in seq[a+1:b])
            if not mid:
                kind="missing"
            elif len(mid)==1:
                q=mid[0]
                kind=("standard" if q==slot else "substitute" if q==-slot else
                      "other-alternative" if q<0 else "other-name")
            else:
                kind=("both" if slot in mid and -slot in mid else "extra-substitute" if -slot in mid else
                      "extra-standard" if slot in mid else "other-two")
            yield slot,direction,left,right,kind,mid,a,b


def primary(key,family,raw):
    units,_=chunks(text_units(raw))
    words,locs=[],[]
    for par,n,start,w,hard in units:
        for i,tok in enumerate(w):
            if tok!="انتهي":
                words.append(tok)
                locs.append((n,start+i+1))
        if hard and words:
            yield Data((key[:2],"seen" if key in OPEN or family in OPEN else
                        "main" if key==family else "additional",key,family),words,locs)
            words,locs=[],[]
    if words:
        yield Data((key[:2],"seen" if key in OPEN or family in OPEN else
                    "main" if key==family else "additional",key,family),words,locs)


def external(group,entry):
    # These secondary comparison texts were previously normalized. Explicit
    # ellipses are not preserved for all. Treat them as descriptive only.
    def bundle(a,b):
        return Data((group,"comparison",entry.key,entry.key),entry.w[a:b],entry.at[a:b])
    j=0
    for i,w in enumerate(entry.w):
        if w=="انتهي":
            if j<i:
                yield bundle(j,i)
            j=i+1
    if j<len(entry.w):
        yield bundle(j,len(entry.w))


def inputs(root):
    for key,family,paras in p.inclusion.readings(root/"collection"):
        yield from primary(key,family,paras)
    for stream in (p.commentary.make(root/"collection"),p.devotional(root/"prayers")):
        for key,rows in groupby(stream,lambda v:v[0]):
            yield from external(key[:2],p.pack(key,((n,t) for _,n,t in rows)))
    for entry in p.samples(root/"school"):
        yield from external(entry.author,entry)
    for entry in p.older(root/"history"):
        yield from external(entry.key.split("v")[0],entry)
    for group,key,family,paras in other_texts(root/"plates"):
        yield from external(group,p.pack(key,((n,normalize(text)) for n,text in paras)))


def frame_words(words):
    """One mark for all things. No merging away letters of attached prepositions."""
    folded=[]
    where=[]
    markers={i:j for i,j,x in mark_list(words,True)
             if words[i].startswith("كل") and not words[i].startswith("كلل")}
    end=-1
    for i,word in enumerate(words):
        if i<=end:
            continue
        if i in markers:
            word="∗"
            end=markers[i]
        folded.append(word)
        where.append(i)
    return folded,where


def recurrent(w,a,b):
    """No name vocabulary. Group repeated left-right contexts within 30 tokens."""
    def changes(vals):
        return len(vals)>=3 and len({w[i] for i in vals})>=2
    live={}
    # Only the previous DISTANCE positions can continue a chain.
    keys={}
    for i in range(a,len(w)-b):
        expired=keys.pop(i-DISTANCE-1,None)
        if expired is not None and live[expired][-1]<i-DISTANCE:
            old=live.pop(expired)
            if changes(old):
                yield old
        context=tuple(w[i-a:i]+w[i+1:i+1+b])
        keys[i]=context
        live.setdefault(context,[]).append(i)
    for positions in live.values():
        if changes(positions):
            yield positions


def mirrors(w):
    """Every allowed slot. Pair adjacent slots in the attested order."""
    prev=None
    for j in range(1,len(w)-2):
        if w[j+2]!="∗":
            continue
        sig=w[j-1],w[j+1]
        if sig==("اردت","قبل"):
            if prev is not None:
                yield prev,None
            prev=j
        elif sig==("اريد","بعد"):
            if prev is not None and j-prev>DISTANCE:
                yield prev,None
                prev=None
            yield prev,j
            prev=None
    if prev is not None:
        yield prev,None


def loc(at,i):
    return ".".join(map(str,at[i]))


def positions(at,seq):
    return "/".join(" ".join(loc(at,i) for i in r.positions) for r in seq)


def read_at(w,seq):
    return "/".join(" ".join(w[i] for i in r.positions) for r in seq)


def values(entries):
    return " ".join(map(str,entries))


def report(folder,out):
    tables,collisions=build()
    rows=[]
    short=[]
    frames=[]
    mirror=[]
    totals=Counter()
    context=[]
    distinctions=[]
    count=Counter()
    ids=defaultdict(set)
    matches=defaultdict(set)
    paired=Counter()
    for (group,part,key,family),w,at in inputs(folder):
        ids[group,part].add(key)
        count[group,part]+=len(w)
        item=(group,part,key,family)
        folded,ix=frame_words(w)
        for q,r in mirrors(folded):
            status=("after-only" if q is None else "before-only" if r is None else
                    "match" if folded[q]==folded[r] else "different")
            paired[group,part,status]+=1
            mirror.append([*item,status,*[s for z in (q,r) for s in
                           (["","",""] if z is None else [loc(at,ix[z]),folded[z],tables[0].get(folded[z],"")])]])
        for window,(a,b) in enumerate([(3,3),(2,1)]):
            for places in recurrent(folded,a,b):
                runs=[(j,tables[0].get(folded[j])) for j in places]
                captures=[(s,d,left,right,k,mid,lo,hi,seq) for seq in candidates(runs)
                          for s,d,left,right,k,mid,lo,hi in outcomes(seq)]
                if captures or (key=="BB00011" and any(at[ix[j]][0]==317 for j in places)):
                    frames.append([*item,str(a)+"/"+str(b),len(places),values(loc(at,ix[j]) for j in places),
                                   values(x or "_" for j,x in runs),
                                   " ".join(f"{s}.{d}.{int(left or right)}.{k}" for s,d,left,right,k,*_ in captures)])
                for s,d,left,right,k,mid,lo,hi,seq in captures:
                    selected=[x for entry in seq[lo:hi+1] for x in entry.positions]
                    # An exact three-slot test cannot skip a slot in the frame.
                    contiguous=selected==[j for j in places if selected[0]<=j<=selected[-1]]
                    short.append([*item,str(a)+"/"+str(b),s,d,int(left),int(right),k,int(contiguous),
                                  values(mid),values(loc(at,ix[j]) for j in selected)])
        for setting,table in zip(["noun","plus-description"],tables):
            for seq in candidates(((j,table.get(t)) for j,t in enumerate(w))):
                for s,d,left,right,k,mid,a,b in outcomes(seq):
                    low=a-int(left)
                    high=b+int(right)
                    sub=seq[low:high+1]
                    x,y=sub[0].positions[0],sub[-1].positions[-1]
                    idx=item+(setting,s,d,int(left),int(right),k,values(mid))
                    row=[*idx,loc(at,x),loc(at,y),positions(at,sub)]
                    rows.append(row)
                    totals[group,part,setting,s,d,int(left or right),k]+=1
                    if setting=="noun" and len(mid)==1 and mid[0]<0:
                        matches[group,part,s,d,int(left or right),-mid[0]].add(key)
                    if (s==14 or -s in mid or (left or right) and k!="standard"):
                        context.append([*row,read_at(w,sub)," ".join(w[max(x-2,0):y+3])])
                        if -s in mid or (s==14 and (left or right)):
                            distinctions.append(row+[read_at(w,sub)])
    out.mkdir(parents=True,exist_ok=True)
    columns="group part pin family "
    sample=columns+"setting slot direction left right kind middle first last positions"
    txt(rows,out,"all-flanks.csv",sample)
    txt(context,out,"body.csv",sample+" terms text")
    txt(distinctions,out,"epithet-places.csv",sample+" terms")
    txt(frames,out,"same-frame.csv",columns+"width length positions slots groups")
    txt(short,out,"frame-windows.csv",columns+"width slot direction left right kind adjacent middle positions")
    txt(mirror,out,"mirror.csv",columns+"result past word1 slot1 present word2 slot2")
    txt([[*k,len(ids[k]),v,*[paired[k+(name,)] for name in ("match","different","before-only","after-only")]]
          for k,v in sorted(count.items())],out,"epithet-panels.csv","group part records words match different before_only after_only")
    labels="standard substitute other-alternative other-name missing both extra-substitute extra-standard other-two"
    txt([[group,part,setting,s,d,anchored,*[totals[group,part,setting,s,d,anchored,n] for n in labels.split()]]
         for group,part in sorted(count) for setting,s,d,anchored in
         product(("noun","plus-description"),range(2,19),(1,-1),(1,0))],out,
        "slot-counts.csv","group part setting slot direction anchored "+labels)
    txt([[*idx,len(names)," ".join(sorted(names))] for idx,names in sorted(matches.items())],out,
        "substitutes.csv","group part slot direction anchored alternative records ids")
    print(len(rows),"flank pairs,",len(frames),"repeated frames,",len(mirror),"doublets. Collisions",collisions)
    for k,v in sorted(totals.items()):
        if k[2]=="noun" and k[-1]=="substitute":
            print(k,v)


def selftest():
    tables,failed=build()
    assert tables[0]["ورضائك"]==-14 and tables[0]["رضاك"]==-14
    assert tables[0]["ومسائلك"]==15 and tables[1]["الرضي"]==-14
    assert tables[0].get("الرضي") is None
    def run(w):
        return [(i,d,l,r,k) for seq in candidates(enumerate(w))
                for i,d,l,r,k,*_ in outcomes(seq) if i==14]
    assert run([12,13,-14,-14,15,16])==[(14,1,True,True,"substitute")]
    assert run([16,15,-14,13])==[(14,-1,True,False,"substitute")]
    assert run([13,14,-14,15])==[(14,1,False,False,"both")]
    assert run([12,13,14]+[None]*30+[15])==[]
    assert run([12,13,14]+[None]*29+[15])==[(14,1,True,False,"standard")]
    assert not list(recurrent("abcabcabc",1,1))
    assert list(recurrent(list("aXbaYbaZb"),1,1))==[[1,4,7]]
    test=("انا الذي اردت قدرتك قبل كلشئ وانا الذي اريد قدرتك بعد كل شيء "
          "وانا الذي اردت رضائك قبل كل شي ء وانا الذي اريد مسائلك بعد كلشئ")
    folded,ix=frame_words(test.split())
    assert [(folded[a],folded[b]) for a,b in mirrors(folded)]==[("قدرتك","قدرتك"),("رضائك","مسائلك")]
    assert len(list(primary("BB00011","BB00011",[(1,"نور…علم انتهى قول")])) )==3
    print("invented comparisons passed",len(tables[0]),len(tables[1]),len(failed))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path,nargs="?")
    parser.add_argument("out",type=Path,nargs="?")
    args=parser.parse_args()
    selftest()
    if args.work:
        report(args.work,args.out)
