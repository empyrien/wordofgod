"""New forecasts after a change of frame. See inverse-plan.md.

Python 3.9+, no arguments runs invented examples.
    python3 -B inverse.py freeze COLLECTION QURAN_JSON PRAYERS NEW_DIR
    # Save forecast files in Git before proceeding.
    python3 -B inverse.py open COLLECTION QURAN_JSON PRAYERS SAME_DIR
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
import json
from math import comb
from pathlib import Path
import sys

from actions import pieces, inclusion
from check_actions import streams
from order_check import encoded, put, digest, load
from praise import EXCLUDE, PANELS, COUNT


HERE=Path(__file__).resolve().parent
RUNS=('direct','changed','literal')
THRESHOLD=.01/3
KULL="عن كل"
MOTIVE=sorted("ذكر وصف عرف".split())
XTRA="BB00038 BH00044 BH00341 BH01269 BH00020".split()


def excluded():
    # Entire list of paired forms, orders and echoes, irrespective of score or noun/verb.
    pins=set(XTRA)
    with (HERE/'trial/praise/cases.jsonl').open(encoding='utf8') as f:
        for line in f:
            x=json.loads(line)
            if x['panel'] in ('BB','BH') and x.get('kind') in ('pair','echo','order'):
                pins.add(x['pin'])
    return EXCLUDE|{inclusion.GROUPS[x]['main'] for x in pins}


@lru_cache(65536)
def strip(w):
    return w[1:] if w[:1] in ('و','ف') else w


@lru_cache(65536)
def small(w):
    # An exclusive spelling key. Priority to long titles, then the attached kaf.
    n=len(w)
    if n==7 and w.startswith("الم") and w[5]=='و':
        return ('T', w[3:5]+w[-1])
    if n==5 and w.startswith("م") and w[3]=='و':
        return ('U', w[1:3]+w[-1])
    if n==6 and w.startswith("ال") and w[3]=='ا':
        return ('D',w[2]+w[-2:])
    if (n==4 and w[-1]=='ك') or (n==5 and w[-2:]=='تك'):
        return ('K', w[:3])
    if n==5 and w.startswith("ال"):
        return ('N',w[2:])
    if n==4 and w[1]=='ا':
        return ('S',w[0]+w[-2:])
    if n==3:
        return ('R',w)
    return ('','')


def build(template,r,ending=""):
    if template in ("L","R"):
        return r
    if template=="K":
        return r+ending
    if template=="N":
        return "ال"+r
    if template in ("D","S"):
        return ("ال" if template=="D" else "")+r[0]+'ا'+r[1:]
    if template in ("T","U"):
        return ("ال" if template=="T" else "")+"م"+r[:2]+'و'+r[2]
    raise ValueError(template)


def position(seg,i):
    x=seg[i]
    return [i,x.par,x.word,x.norm]


def normal_intro(w):
    base=strip(w)
    return base if 2<=len(base)<=10 else ''


def context(w,i):
    """At slot i. Access is restricted to the present and preceding tokens."""
    if i<1:
        return ''
    prev=w[i-1]
    if prev=="ما" and i>=3 and w[i-2]=="كل" and strip(w[i-3])=="عن":
        return KULL
    if prev=="كل" and i>=2 and strip(w[i-2])=="عن":
        # Do not issue a slot twice in عن كل ما X.
        return '' if w[i]=="ما" else KULL
    return normal_intro(prev)


def forecast(run,side,seg,slots,before,after,keys,j,style):
    # Predicted words come from the first row only. j is the last exposed word.
    todo=keys[-2::-1] if side=="C" else keys[1:]
    suffix=seg[j].norm[3:] if style=="K" else ""
    return dict(rule=run,side=side,start=[position(seg,i) for i in slots],
                cue=position(seg,j),first=before,new=after,keys=keys,style=style,
                calls=[build(style,k,suffix) for k in todo])


def scan(seg,tally):
    """An opening may issue at most one forecast per rule and side.
    For direct the first joined وانت governs, even if what follows is unsuitable.
    For changed and literal find the first key recurrence, *then* check its frame.
    """
    w=[t.norm for t in seg]
    prev={}
    exact=[]
    for i in range(1,len(w)):
        intro=context(w,i)
        if not intro:
            continue
        word=w[i]
        if intro==KULL:
            # One head is allowed between the two clauses.
            did=i-(3 if w[i-1]=='ما' else 2)
            if not ((len(word)==4 and word[-1]=="ك") or (len(word)==5 and word[-2:]=="تك")):
                exact=[]
            else:
                tally["direct.kaf"]+=1
                if exact and did-exact[-1] not in (1,2):
                    exact=[]
                exact=(exact+[i])[-3:]
                if len(exact)==3:
                    tally["direct.three"]+=1
                    keys=[w[k][:3] for k in exact]
                    if len(set(keys))==3:
                        tally["direct.distinct"]+=1
                        jj=next((x for x in range(i+1,min(i+26,len(w))) if w[x]=="وانت"),None)
                        if jj is not None:
                            tally["direct.address"]+=1
                            if jj+1<len(w):
                                j=jj+1
                                style,found=small(w[j])
                                if style=="T":
                                    tally["direct.title"]+=1
                                    for side,k in (("C",2),("A",0)):
                                        if found==keys[k]:
                                            tally["direct."+side]+=1
                                            yield forecast("direct",side,seg,exact,KULL,"وانت",keys,j,"T")
        h=prev.get(intro,())
        prev[intro]=(h+(i,))[-2:]
        if len(h)!=2 or not (2<=i-h[1]<=12 and 2<=h[1]-h[0]<=12):
            continue
        slots=(*h,i)
        tally["frames.three"]+=1
        if not all(3<=len(w[k])<=10 for k in slots):
            continue
        raw=[w[k] for k in slots]
        if len(set(raw))!=3:
            continue
        tally["frames.literal"]+=1
        forms=[small(x) for x in raw]
        tag=forms[0][0]
        roots=[r for f,r in forms]
        changed=bool(tag and all(f==tag for f,r in forms) and len(set(roots))==3)
        if changed:
            tally["frames.form"]+=1
        # The first return may fail, in which case no later return can replace it.
        pending=set(("A","C"))
        other=pending.copy() if changed else set()
        for j in range(i+2,min(len(w),i+26)):
            if not (pending or other):
                break
            z=w[j]
            if pending and z in (raw[0],word):
                side="C" if z==word else "A"
                if side in pending:
                    pending.remove(side)
                    frame=context(w,j)
                    tally["literal."+side+".pickup"]+=1
                    if frame:
                        state="same" if frame==intro else "different"
                        tally["literal."+side+"."+state]+=1
                        yield forecast("literal",side,seg,slots,intro,frame,raw,j,"L")
            if other:
                style,found=small(z)
                if found in (roots[0],roots[2]):
                    side="C" if found==roots[2] else "A"
                    if side in other:
                        other.remove(side)
                        frame=context(w,j)
                        tally["changed."+side+".pickup"]+=1
                        if style==tag:
                            tally["changed."+side+".unmoved"]+=1
                        elif frame:
                            state="same" if frame==intro else "different"
                            tally["changed."+side+"."+state]+=1
                            yield forecast("changed",side,seg,slots,intro,frame,roots,j,style)


def read(seg,row,w=None):
    """A missing, damaged or interrupted pair stays missing. No re-start."""
    j=row["cue"][0]
    if w is None:
        w=[t.norm for t in seg]
    got=[]
    for i in range(j+1,min(j+25,len(w)+1)):
        # At i=len(w) there can be a final introducer and a missing word.
        if row["rule"]=="direct":
            match=w[i-1]=="وانت"
        elif i<len(w):
            match=context(w,i)==row["new"]
        else:
            match=False
        if match:
            a=j if not got else got[-1][0]
            if not (2<=i-a<=12) or i==len(w):
                break
            got.append(position(seg,i))
            if len(got)==2:
                break
    answer=[g[-1] for g in got]
    call=row["calls"]
    correct=[k<len(answer) and answer[k]==c for k,c in enumerate(call)]
    assert len(set(call))==2
    return dict(got=got,each=correct,both=answer==call,other=answer==call[::-1])



def classify(rows):
    """Keep the first cut of a family. Never select a more successful downstream cut."""
    rows.sort(key=lambda x:(x['panel'],x['pin'],x['seg'],x['cue'][0],
                             x['start'][0][0],x['rule'],x['side']))
    seen=excluded()
    groups=set()
    triples=set()
    for n,row in enumerate(rows,1):
        row["id"]=n
        g=row['family']
        keys=row['keys']
        old=sorted(keys)==MOTIVE or sorted(small(k)[1] for k in keys)==MOTIVE
        unit=(row["panel"],row["rule"],row["side"])
        family=unit+(g,)
        triple=unit+tuple(sorted(keys))
        if row["first"]==row["new"]:
            state="unchanged"
        elif g in seen or old:
            state="exposed"
        elif family in groups:
            state="later"
        else:
            groups.add(family)
            if triple in triples:
                state="repeated"
            else:
                triples.add(triple)
                state="primary"
        row["status"]=state


def lines(rows):
    return ''.join(json.dumps(r,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for r in rows).encode('utf8')


def inputs():
    root=HERE.parent
    return {k:digest((root/k).read_bytes()) for k in (
        'opus-third/inverse-plan.md','opus-third/inverse-method.md','opus-third/inverse.py',
        'opus-third/praise.py','opus-third/trial/praise/cases.jsonl','opus-third/actions.py',
        'opus-third/check_actions.py','opus-third/span.py','opus-third/study.py',
        'all-records/inclusion.py','blind/predict.py')}


def freeze(data,dest):
    dest.mkdir(exist_ok=False)
    counts=Counter()
    tallies={k:Counter() for k in PANELS}
    forecasted=[]
    for lab,pin,g,paras in streams(*data):
        counts[lab]+=1
        for m,seg in enumerate(pieces(paras),1):
            for task in scan(seg,tallies[lab]):
                task.update(panel=lab,pin=pin,family=g,seg=m)
                forecasted.append(task)
    assert counts==COUNT
    classify(forecasted)
    report={}
    for k in PANELS:
        report[k]={"funnel":tallies[k],"rows":Counter('.'.join([r['rule'],r['side'],r['status']])
                    for r in forecasted if r["panel"]==k)}
        print(k,len([r for r in forecasted if r["panel"]==k]),'primary',[(r,report[k]['rows'][r+'.C.primary']) for r in RUNS])
    payload=lines(forecasted)
    put(dest/'forecast.jsonl',payload)
    put(dest/'seal.json',encoded(dict(records=counts,counts=report,omit=sorted(excluded()),
         sha256=digest(payload),inputs=inputs(),rows=len(forecasted))))
    print(len(forecasted),digest(payload))


def tail(a,b):
    n=a+b
    return sum(comb(n,i) for i in range(a,n+1))/2**n if n else 1.0


def measure(rows):
    total=len(rows)
    both=sum(x["both"] for x in rows)
    other=sum(x["other"] for x in rows)
    p=tail(both,other)
    return dict(n=total,both=both,other=other,neither=total-both-other,
                decisive=both+other,tail=p,first=sum(x['each'][0] for x in rows),
                second=sum(x["each"][1] for x in rows),
                n_got=[sum(len(x["got"])==i for x in rows) for i in range(3)],
                enough=total>=12,meets=total>=12 and 2*both>total and p<=THRESHOLD)


def uncover(data,dest):
    book=load(dest/'seal.json')
    raw=(dest/'forecast.jsonl').read_bytes()
    assert not (dest/'answers.jsonl').exists()
    assert book["inputs"]==inputs() and book["sha256"]==digest(raw)
    forecasts=[json.loads(l) for l in raw.splitlines()]
    work=defaultdict(list)
    for r in forecasts:
        work[r["panel"],r["pin"],r["seg"]].append(r)
    order=[]
    counts=Counter()
    seen={(k,p) for k,p,m in work}
    for lab,pin,g,paras in streams(*data):
        counts[lab]+=1
        if (lab,pin) not in seen:
            continue
        for m,seg in enumerate(pieces(paras),1):
            tasks=work.pop((lab,pin,m),())
            if not tasks:
                continue
            w=[x.norm for x in seg]
            for r in tasks:
                assert r["family"]==g and all(position(seg,v[0])==v for v in r['start']+[r['cue']])
                order.append(dict(**r,**read(seg,r,w)))
    assert not work and len(order)==len(forecasts)==book['rows'] and counts==COUNT
    order.sort(key=lambda x:x["id"])
    assert [x['id'] for x in order]==list(range(1,len(order)+1))
    score={}
    for rule in RUNS:
        part={}
        for panel in PANELS:
            part[panel]={}
            for side in ("C","A"):
                s=[x for x in order if (x["rule"],x["panel"],x["side"])==(rule,panel,side)]
                part[panel][side]={name:measure([x for x in s if x["status"] in labels])
                    for name,labels in (('primary',{'primary'}),('family',{'primary','repeated'}),
                        ('all',{'primary','later','repeated'}),('same_frame',{'unchanged'}),
                        ('exposed',{'exposed'}))}
            u=part[panel]["C"]["primary"]
            print(rule,panel,'cuts',u['n'],'both',u['both'],'restart',u['other'],'p',round(u['tail'],5))
        ok=all(part[p]["C"]["primary"]["meets"] for p in ('BB','BH'))
        enough=all(part[p]["C"]["primary"]["enough"] for p in ('BB','BH'))
        score[rule]=dict(panel=part,enough=enough,passed=ok)
    results=lines(order)
    put(dest/"answers.jsonl",results)
    put(dest/"score.json",encoded(dict(forecast=book["sha256"],sha256=digest(results),rules=score)))


def check():
    intro="انزهك عن كل ما ذكرتك و اقدسك عن كل وصفتك و اعظمك عن كل ما عرفك لا اله الا انت "
    heads="المعروف الموصوف المذكور".split()
    def probe(t,rule="direct",side="C"):
        found=[]
        for seg in pieces([(1,t)]):
            for x in scan(seg,Counter()):
                if x["rule"]==rule and x["side"]==side:
                    found.append(dict(**x,**read(seg,x)))
        return found
    for pre in (intro,intro.replace("كل وصفتك","كل ما وصفتك")):
        for order in permutations(heads):
            line=pre+" و انت "+" و انت ".join(order)
            for rule in ("changed","direct"):
                rows=probe(line,rule)
                if rule=="direct":
                    assert bool(rows)==(order[0]==heads[0])
                if rows and order[0]==heads[0]:
                    assert rows[0]["both"]==(list(order)==heads)
                    assert rows[0]["other"]==(list(order[1:])==heads[:0:-1])
                    assert rows[0]["calls"]==heads[1:]
    t=intro+" وانت المعروف"
    assert all(probe(t,k)[0]["calls"]==heads[1:] for k in ("changed","direct"))
    for end in (""," ... و انت الموصوف وانت المذكور"," انتهى و انت الموصوف"," ثم"*12+" وانت الموصوف"):
        assert not probe(t+end)[0]["got"]
    assert not probe(t+" وانت المحبوب وانت الموصوف وانت المذكور")[0]["both"]
    assert not probe(intro+" ثم"*25+" وانت المعروف")
    assert not probe(intro.replace("اقدسك","اقدسك ثم")+" و انت المعروف")
    assert not probe(t.replace("عرفك","عرفك ..."))
    l="بعد بدر بعد نجم بعد شمس قبل شمس "
    for end,expected in (("قبل نجم قبل بدر",(True,False)),("قبل بدر قبل نجم",(False,True)),
                         ("قبل شمس قبل بدر",(False,False)),("",(False,False))):
        r=probe(l+end,"literal")[0]
        assert (r["both"],r["other"])==expected
        assert r["keys"]==['بدر','نجم','شمس']
    assert probe(l.replace("قبل","بعد")+" بعد نجم بعد بدر","literal")[0]["new"]=="بعد"
    assert probe(l.replace("قبل شمس","قبل بدر")+" قبل نجم قبل شمس","literal","A")[0]["both"]
    fake=dict(family="new",pin="new",seg=1,panel="BB")
    tests=[dict(**probe(l,"literal")[0],**fake) for _ in range(4)]
    tests[2].update(family='z',pin='z')
    tests[3].update(family='y',pin='y')
    classify(tests)
    assert [r["status"] for r in tests]==['primary','later','repeated','repeated']
    assert tail(3,1)==5/16 and tail(0,0)==1 and measure([])["meets"] is False
    assert all(build(small(k)[0],small(k)[1],k[3:])==k for k in heads+
               "موصوف الذاكر ذكرتك ذكرك الذكر ذاكر ذكر".split())
    print("Permutation, interrupted, spaced, cropped, duplicate and restart cases pass.")


if __name__=="__main__":
    check()
    if len(sys.argv)>1:
        assert len(sys.argv)==6
        {'freeze':freeze,'open':uncover}[sys.argv[1]](list(map(Path,sys.argv[2:5])),Path(sys.argv[5]))
