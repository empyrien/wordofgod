"""Grammatical diagnostic with repeated air. See enclosing-plan.md.
python3 -B enclosing.py [SOURCE_ROOT NEW_OUTPUT NEW_PRIVATE_CONTEXTS]
"""
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
from eye import stream,KNOWN,normal,article,ART,MASC,SEE,FIRST,writed
import sys,json,re

STOP=set("هذا هذه ذلك تلك ذالك ان وما لم لن الا اذا تري علي في هو هي كان ما قد لو كل شئ شيء شيي قل لا من يا لكم له ولي للذي عند كذلك".split())
FINITE=re.compile(r"[وف]?ا([^ا])ا([^ا])ت?$")
NOMINAL=re.compile(r"[وف]?م([^ا])ي([^ا])ه?$")
AFFIX=re.compile(r"[وف]?(?:[بك]?(?:ال)?|ل)(?:احاط(?:ت|تا|وا|ا|ان|ون|ين)?|محيط(?:ه|ت|تا|ان|ون|ين)?)(?:ني|نا|ك|كم|كن|كما|ها|هما|هم|هن|ه)$")
COLUMNS="panel pin family model loc1 loc2 word1 word2 leftform rightform root subject1 object1 subject2 object2 pairs cue named".split()


@lru_cache(maxsize=80000)
def extended(token):
    m=FINITE.fullmatch(token)
    if m:return "finite","".join(m.groups())
    m=NOMINAL.fullmatch(token)
    if m:return "active","".join(m.groups())


@lru_cache(maxsize=80000)
def literal(token):
    if MASC.fullmatch(token):
        return ("finite" if "احاط"in token else "active"),"حط"


@lru_cache(maxsize=80000)
def wide(token):
    z=token[1:]if token.startswith(("و","ف")) else token
    if z in STOP or token in STOP:return
    m=ART.fullmatch(token)
    if m:z=m[1]
    if len(z)>=3 and z not in STOP:return z


def endpoint(i,names,terms,side):
    for u in range(1,5):
        j=i+u*side
        if j<0 or j>=len(names) or terms[j]:return
        if names[j]:return names[j]


def analyse(words,loc,panel,pin,family,model,stats,contexts):
    broad=(model=="any")
    global_=(model=="other")
    names=[(wide(t)if broad else article(t))for t in words]
    terms=[(extended(t)if global_ else literal(t))for t in words]
    ids=[j for j,t in enumerate(terms)if t and (not global_ or t[1]!="حط")]
    aligned={}
    stats["forms"]+=len(ids)
    for i in ids:
        sub=endpoint(i,names,terms,-1)
        obj=endpoint(i,names,terms,1)
        if sub and obj and sub!=obj:
            aligned[i]=(sub,obj)
    stats["two_nouns"]+=len(aligned)
    for e,i in enumerate(ids):
        a,root=terms[i]
        if global_ and a!="finite":continue
        for t in range(e+1,len(ids)):
            j=ids[t]
            if j-i>(32 if global_ else 64):break
            if global_ and terms[j]!=("active",root):continue
            primary=global_ or (t==e+1 and j-i<=32)
            if primary:stats["within_32"]+=1
            if i in aligned and j in aligned:
                x,y=aligned[i];u,v=aligned[j]
                result="swapped"if x==v and y==u else "kept"if (x,y)==(u,v) else "different"
                cue=int(any(w in SEE|FIRST for w in words[i+1:j]))
                strong=int(bool(cue and result=="swapped"and a=="finite"and terms[j][0]=="active"))
                if primary:
                    stats["comparable"]+=1
                    stats[result]+=1
                    stats["witness"]+=strong
                    stats["with_sight"]+=cue
                if primary or result=="swapped":
                    info=dict(panel=panel,pin=pin,family=family,model=model if primary else model+"-extended",
                              loc1=loc[i],loc2=loc[j],word1=i+1,word2=j+1,leftform=words[i],rightform=words[j],root=root,
                              subject1=x,object1=y,subject2=u,object2=v,pairs=result,cue=cue,named=strong)
                    if contexts is not None and result!="different":
                        contexts.append(dict(**info,passage=" ".join(words[max(0,i-13):j+14])))
                    yield info
            if global_:break


def check():
    full=normal("ولكن احاطة العلم والغلبة لا احاطة الجسدية في الجسد ترى ذلك الهواء قد أحاط ذلك الهيكل ولكن في ذلك لو ترى بعين الحقيقة ترى الهيكل محيط بالهواء وكل شيء لا الهواء محيط به إذ الهواء خلق مثل كل شيء لا بد أن يخلق به وهو العلة لكل شيء")
    def test(w,m):
        return list(analyse(w,list(range(len(w))),"T","T","T",m,Counter(),None))
    a=test(full,"strict")
    # احاطه is also admitted as a possible suffix. In this example it
    # is a noun, so require the one *swapped* pair, not one possible pair.
    assert len(a)==2 and a[0]["leftform"]=="احاطه" and a[0]["pairs"]=="different"
    a=[x for x in a if x["pairs"]=="swapped"]
    assert len(a)==1 and a[0]["named"]==1 and a[0]["subject1"]=="هواء" and a[0]["subject2"]=="هيكل"
    assert not test(full,"other")
    x=normal("الحاكم قد اقام ذلك العامل لو تري العامل مقيم بالحاكم")
    t=test(x,"other")
    assert len(t)==1 and t[0]["named"]==1
    assert test(list(reversed(x)),"other")==[]
    y=normal("اللّيل احاط بالنهار وان النهار محيط بالليل")
    assert test(y,"strict")[0]["pairs"]=="swapped" and not test(y,"strict")[0]["named"]
    assert not test(normal("الحاكم احاط به"),"strict")
    print("Full air comparison and four manufactured controls passed")


def run(root,dest,private):
    dest.mkdir()
    counts=defaultdict(Counter);forms=Counter()
    rows=[];contexts=[]
    for panel,pin,work,paras in stream(root):
        if panel in ("BB","BH") and work==KNOWN:panel="calibration"
        words=[];loc=[]
        for n,s in paras:
            line=normal(s);words.extend(line)
            loc.extend(f"{n}.{i+1}"for i in range(len(line)))
        for w in words:
            if literal(w) or AFFIX.fullmatch(w):
                forms[(panel,w,int(bool(literal(w))),int(bool(AFFIX.fullmatch(w))))]+=1
        for model in ("strict","any","other"):
            if model=="other" and panel=="calibration":continue
            stats=counts[panel,model]
            stats["records"]+=1
            rows.extend(analyse(words,loc,panel,pin,work,model,stats,contexts))
    cols="records forms two_nouns within_32 comparable different swapped kept with_sight witness".split()
    writed(dest,"pairs",COLUMNS,rows)
    writed(dest,"counts",["panel","model"]+cols,[dict(panel=p,model=m,**{k:t[k]for k in cols})
           for (p,m),t in sorted(counts.items())])
    writed(dest,"forms",["panel","word","predicate","affixed","tokens"],
        [dict(panel=p,word=w,predicate=z,affixed=a,tokens=n) for (p,w,z,a),n in sorted(forms.items())])
    with private.open("x",encoding="utf-8") as f:
        for x in contexts:f.write(json.dumps(x,ensure_ascii=False)+"\n")
    assert any(x['pin']=='BB00005' and x['model']=='strict' and x['loc1'].startswith('1362.') and x['named'] for x in rows)
    print(len(rows),len(contexts))


if __name__=="__main__":
    check()
    if len(sys.argv)>1:run(*(Path(p)for p in sys.argv[1:]))
