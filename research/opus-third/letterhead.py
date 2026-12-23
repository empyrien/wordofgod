"""Address tests for letterhead-plan.md. Python 3.9+ standard library.

python3 -B letterhead.py
python3 -B letterhead.py freeze COLLECTION QURAN_JSON PRAYERS NEW_FOLDER
# Commit the forecasts and seal before opening.
python3 -B letterhead.py open COLLECTION QURAN_JSON PRAYERS SAME_FOLDER
"""
from bisect import bisect_left
from collections import Counter,defaultdict,deque
from functools import lru_cache
import gzip
import json
from math import comb
from pathlib import Path
import sys

from actions import pieces,inclusion
from check_actions import streams
from inverse import excluded,strip,inputs,lines,position
from order_check import load,put,digest,encoded
from praise import COUNT,PANELS


HERE=Path(__file__).resolve().parent
VOCAB=HERE.parent/"order-clues/bridge-titles.txt"
NAMES=set(VOCAB.read_text(encoding='utf8').split())
assert len(NAMES)==191
INTRO={'هو','الله','انا','انت'}
BOOK={"كتاب","الكتاب","لكتاب"}
A=("العزيز","المحبوب")
B=("المهيمن","القيوم")
SOURCES={"BB00426","BB00550"}
OMIT=SOURCES|set("BB00499 BB00247 BH00102 BH01124 BH03636 BH01697".split())
RULES=("book","wider","opening","rolling","from","between","with","without")


def source(collection):
    # Previously read source of the hypothesis only.
    for p,g,paras in inclusion.readings(collection,"BB"):
        if p=="BB00550":
            w=[x.norm for x in next(pieces(paras))]
            k=next(j for j in range(2,len(w)) if w[j-2:j]==["من","الله"])
            return {tuple(w[i:i+8]) for i in range(k-7)}
    raise ValueError("Missing example")


def block(seg):
    return [x.norm for x in seg]


def pairs(w):
    n=len(w)
    for i in range(n-2):
        if strip(w[i]) not in INTRO or w[i+1] not in NAMES or w[i+2] not in NAMES:
            continue
        if w[i+1]==w[i+2] or (i+3<n and w[i+3] in NAMES):
            continue
        if i and strip(w[i])=='الله' and strip(w[i-1])=='بسم':
            continue
        yield i


def address(w,a,b,j,source8):
    # The cut j is the last observed word. Require both introductions to be before it.
    x,y=w[a+1:a+3],w[b+1:b+3]
    assert a<b and b+2<j
    copied=any(tuple(w[k:k+8]) in source8 for i in [a+1,a+2,b+1,b+2]
               for k in range(max(0,i-7),min(i+1,j-6)))
    return dict(A=x,B=y,at=[a,b],copy=copied,calls=y+['الي','الله']+x)


def add_to(c,key,indices):
    c[key+'.introducers']+=1
    if len(indices)!=2:
        c[key+('.lt2' if len(indices)<2 else '.gt2')]+=1
        return False
    return True


def title_tasks(w,ps,c,roll,first,offset,references):
    n=len(w)
    def select(lo,i,rule):
        # A pair must finish before the marker at i. Only earlier words are candidates.
        use=ps[bisect_left(ps,lo):bisect_left(ps,i-2)]
        if add_to(c,rule,use):
            a,b=use
            if w[a+1:a+3]==w[b+1:b+3]:
                c[rule+'.repeat']+=1
            else:
                c[rule+'.eligible']+=1
                return address(w,a,b,i+1,references)
        return None

    c['pairs']+=len(ps)
    for i in range(n-1):
        if strip(w[i])=='الله' and w[i+1:i+4]==['لا','اله','الا']:
            # Keep every index so the first within the given span can be used.
            roll.append(i)
        if strip(w[i])!='من' or w[i+1]!='الله':
            continue
        c['from_God']+=1
        if i and strip(w[i-1]) in BOOK:
            c['book.markers']+=1
            found='book' in first
            first.add('book')
            while roll and roll[0]<i-120:
                roll.popleft()
            # The preamble and both pairs must precede the word for book.
            cut=roll[0] if roll and roll[0]+3<i-1 else None
            if cut is None:
                c["book.no_profession"]+=1
                task=None
            else:
                task=select(cut,i,'book')
            yield "book",i+1,dict(task or {},marker=w[i-1],repeat=found,eligible=bool(task))
        if offset+i+1<200:
            task=select(max(0,i-100),i,'wider')
            if task:
                found='wider' in first
                first.add('wider')
                yield 'wider',i+1,dict(task,repeat=found,eligible=True)
    for r,(a,b) in enumerate(zip(ps,ps[1:])):
        if w[a+1:a+3]==w[b+1:b+3]:
            c['pairs.equal']+=1
            continue
        # The next introducer can coincide with the token that ends the second pair.
        # The only fact used about that token is that it is not a third title.
        if not offset and r==0 and b+2<200:
            c['opening.starts']+=1
            yield "opening",b+2,dict(at=[a,b],A=w[a+1:a+3],B=w[b+1:b+3],bound=200)
        if b+2<a+100:
            c["rolling.starts"]+=1
            yield 'rolling',b+2,dict(at=[a,b],A=w[a+1:a+3],B=w[b+1:b+3],bound=a+100)


def joined(x):
    return x.norm.startswith("و") and len(x.norm)>1


def spaced(x):
    return joined(x) and len(x.text.split())>=2 and x.text.split()[0]=='و'


@lru_cache(65536)
def definite(t):
    return 4<=len(t)<=14 and t.startswith("ال")


def endpoints(seg,w,c):
    # A dictionary for the most recent completed X وY. We score only where one
    # of its members is actually supplied before the new cut.
    prior={"ar":{},"fa":{}}
    def offer(language,x,y,h):
        if x==y:
            return
        prior[language][x]=(h,x,y,'same')
        prior[language][y]=(h,x,y,'reverse')
        c[language+'.coordinate']+=1
    for i in range(len(w)):
        if i>=2 and joined(seg[i-1]):
            x,y=w[i-2],w[i-1][1:]
            if definite(x) and definite(y):
                offer("ar",x,y,i-2)
            if spaced(seg[i-1]) and 3<=len(x)<=14 and 3<=len(y)<=14:
                offer("fa",x,y,i-2)
        z=strip(w[i])
        if z not in ('من','از','بين') or i+1>=len(w):
            continue
        between=z=='بين'
        if between:
            allowed=("ar","fa")
        elif i+2<len(w) and (z,w[i+2]) in (('من','الي'),('از','به')):
            allowed=("ar",) if z=='من' else ("fa",)
        else:
            continue
        rule='between' if between else 'from'
        c[rule+".marker"]+=1
        word=w[i+1]
        for language in allowed:
            earlier=prior[language].get(word)
            if not earlier:
                continue
            h,x,y,order=earlier
            if i-h>100:
                c[rule+".too_far"]+=1
                continue
            assert h+1<i
            c[rule+"."+language+"."+order]+=1
            yield rule,i+(1 if between else 2),dict(language=language,order=order,
                    start=h,marker=i,A=[x],B=[y],call=y if order=='same' else x)
            break


def pronouns(w,c):
    # Each occurrence of مني is tried once. A link belongs to the first following
    # مني only, even if the next word is wrong.
    frm=linked=-100
    for i,t in enumerate(w):
        x=strip(t)
        if x=='الي':
            if any(strip(w[j])=='من' for j in range(max(0,i-9),i-1)):
                frm=linked=i
                c['pronoun.links']+=1
        if x=='مني':
            c['pronoun.all']+=1
            launched=('with' if i-linked<=30 else 'without' if i-frm>40 else None)
            linked=-100
            if launched:
                c["pronoun."+launched]+=1
                yield launched,i,dict(gift=i>0 and strip(w[i-1])=='هدية',call='اليك')


def trial(seg,ps,w,r):
    rule=r["rule"]
    j=r["cut"][0]
    assert position(seg,j)==r["cut"]
    if rule in ("book","wider"):
        observed=w[j+1:j+7]
        if not r["eligible"]:
            # Needed only for the other-family address baseline.
            return dict(observed=observed)
        x,y=r["A"],r["B"]
        sender=observed[:2]
        receiver=observed[4:]
        return dict(observed=observed,correct=observed==r["calls"],
                    sender=sender==y,recipient=receiver==x,
                    middle=observed[2:4]==["الي","الله"],
                    prefix=sum(1 for a,b in zip(observed,r['calls']) if a==b),
                    trunc=len(observed)<6)
    if rule in ("opening","rolling"):
        hi=r["bound"]
        k=bisect_left(ps,j+1)
        loc=[v for v in ps[k:k+2] if v+2<hi]
        z=[w[i+1:i+3] for i in loc]
        return dict(got=z,where=[position(seg,i) for i in loc],
                    mirror=z==[r['B'],r['A']],repeat=z==[r['A'],r['B']],
                    recent=z[:1]==[r['B']],initial=z[:1]==[r['A']],
                    address=len(loc)==2 and w[loc[0]-1:loc[0]+1]==['من','الله']
                              and w[loc[1]-1:loc[1]+1]==['الي','الله'])
    if rule in ("between","from"):
        z=seg[j+1] if j+1<len(seg) else None
        good=z is not None
        if good and rule=="between":
            good=(joined(z) if r["language"]=="ar" else spaced(z))
        observed=(z.norm[int(rule=="between"):] if good else None)
        return dict(observed=observed,correct=observed==r['call'],present=good,
                    at=position(seg,j+1) if z else None)
    assert rule in ("with","without")
    observed=w[j+1] if j+1<len(w) else None
    return dict(observed=observed,correct=observed==r['call'])


def body(data):
    counts=Counter()
    panel={lab:Counter() for lab in PANELS}
    refs=source(data[0])
    for lab,pin,g,paras in streams(*data):
        c=panel[lab]
        counts[lab]+=1
        first=set()
        offset=0
        for m,seg in enumerate(pieces(paras),1):
            w=block(seg)
            ps=list(pairs(w))
            for gen in (title_tasks(w,ps,c,deque(),first,offset,refs),endpoints(seg,w,c),pronouns(w,c)):
                for name,j,details in gen:
                    yield dict(panel=lab,pin=pin,family=g,seg=m,cut=position(seg,j),
                               loc=offset+j,rule=name,**details)
            offset+=len(seg)
        c["tokens"]+=offset
    assert counts==COUNT
    yield dict(records=counts,tally=panel)


def mask():
    return excluded()|{inclusion.GROUPS[x]["main"] for x in OMIT}


def unordered(x):
    return tuple(sorted([tuple(x["A"]),tuple(x["B"])])) if 'A' in x else ()


def qualify(rows):
    out=mask()
    fams=set()
    used=set()
    rows.sort(key=lambda x:(x["panel"],x["pin"],x["seg"],x["cut"][0],x["rule"]))
    for n,r in enumerate(rows,1):
        rule=r["rule"]
        r["id"]=n
        group=(r["panel"],rule)
        fam=group+(r["family"],)
        duo=group+unordered(r)
        if r['family'] in out:
            code='seen'
        elif r.get('repeat',False):
            code='another'
        elif not r.get("eligible",True):
            code='no_setup'
        elif fam in fams:
            code='later'
        else:
            fams.add(fam)
            if r.get('copy'):
                code='copied'
            elif duo in used and rule not in ("with","without"):
                code='duplicate'
            else:
                used.add(duo)
                code='vote'
        r['status']=code


def stages():
    d=inputs()
    for p in (HERE/'letterhead.py',HERE/'letterhead-plan.md',HERE/'letterhead-method.md',VOCAB):
        d[p.name]=digest(p.read_bytes())
    return d


def writegz(target,payload):
    with target.open('xb') as f:
        with gzip.GzipFile(filename='',fileobj=f,mode='wb',mtime=0) as z:
            z.write(payload)
    assert gzip.decompress(target.read_bytes())==payload


def freeze(data,dest):
    dest.mkdir(exist_ok=False)
    rows=list(body(data))
    meta=rows.pop()
    qualify(rows)
    raw=lines(rows)
    writegz(dest/'before.jsonl.gz',raw)
    totals=Counter((r['panel'],r['rule'],r['status']) for r in rows)
    meta.update(inputs=stages(),excluded=sorted(mask()),rows=len(rows),sha256=digest(raw),
                opportunities={'.'.join(k):v for k,v in totals.items()})
    put(dest/'seal.json',encoded(meta))
    print(meta["sha256"],len(rows))
    for p in PANELS:
        print(p,[totals[p,r,'vote'] for r in RULES])


def sign(a,b):
    return sum(comb(a+b,i) for i in range(a,a+b+1))/2**(a+b)


def leaders(counter):
    if not counter:
        return None
    highest=max(counter.values())
    return min(k for k,n in counter.items() if n==highest)


def rivals(rows):
    # Six literal words after all book markers in the other non-exposed families.
    # Keep the first complete book address per family in the reference set.
    bases=defaultdict(dict)
    banned=mask()
    for r in rows:
        if r["rule"]=="book" and len(r['observed'])==6 and r['family'] not in banned:
            bases[r['panel']].setdefault(r['family'],tuple(r['observed']))
    for r in rows:
        if r["rule"] not in ('book','wider') or not r["eligible"]:
            continue
        counts=Counter(z for g,z in bases[r['panel']].items() if g!=r["family"])
        top=leaders(counts)
        x,y=r['A'],r['B']
        tr=['الي','الله']
        modes=dict(same=x+tr+y,recent=y+tr+y,fixed=list(B)+tr+list(A),common=list(top) if top else None)
        r["rival"]={k:dict(calls=v,disagrees=v!=r["calls"],hit=v==r["observed"]) if v else None for k,v in modes.items()}
        r['base_n']=sum(counts.values())


def joint(score):
    d=dict(n=len(score))
    for k in ("correct","sender","recipient","middle","trunc"):
        d[k]=sum(x[k] for x in score)
    d["tokens"]=Counter(x["prefix"] for x in score)
    d["contrasts"]={}
    for k in ('same','recent','fixed','common'):
        ok=[x for x in score if x['rival'][k]]
        disagreements=[r for r in ok if r["rival"][k]["disagrees"]]
        a=sum(r['correct'] for r in disagreements)
        b=sum(r["rival"][k]["hit"] for r in disagreements)
        d['contrasts'][k]=dict(available=len(ok),different=len(disagreements),forecast_only=a,
           rival_only=b,equal=len(ok)-a-b,p=sign(a,b))
    d["meets"]=d['n']>=12 and d['correct']*2>d['n'] and d['contrasts']['fixed']['different']>=6 and all(
               q['p']<=.01 and q['forecast_only']>q['rival_only'] for q in d['contrasts'].values())
    return d


def counts(rows,rule):
    if rule in ('book','wider'):
        return joint(rows)
    if rule in ('opening','rolling'):
        result={k:sum(r[k] for r in rows) for k in ("mirror","repeat","recent","initial","address")}
        result['n']=len(rows)
        result['following']=Counter(len(r['got']) for r in rows)
        for k in ('mirror','repeat'):
            result['address_'+k]=sum(r[k] and r['address'] for r in rows)
        result['prior']=Counter(r['typical'] for r in rows)
        result['unusual_mirror']=sum(r['mirror'] and r['typical']=='same' for r in rows)
        return result
    if rule in ('from','between'):
        return {k:dict(n=sum(r['order']==k for r in rows),hit=sum(r['correct'] and r['order']==k for r in rows),
                       available=sum(r['present'] and r['order']==k for r in rows))
                  for k in ('reverse','same')}
    return dict(n=len(rows),hit=sum(r['correct'] for r in rows),gift=sum(r['gift'] for r in rows),
                gift_hit=sum(r['gift'] and r['correct'] for r in rows))


def assign_order(rows):
    common=defaultdict(dict)
    excluded_groups=mask()
    for r in rows:
        if r["rule"]=='rolling' and r["loc"]-r['cut'][0]+r['at'][0]>=200 and r['family'] not in excluded_groups:
            common[r['panel'],unordered(r)].setdefault(r['family'],r["A"])
    reference={k:Counter(tuple(r) for r in v.values()) for k,v in common.items()}
    for r in rows:
        if r["rule"] in ("opening","rolling"):
            key=r['panel'],unordered(r)
            prior=reference.get(key,{})
            votes=[]
            for item in [r["A"],r["B"]]:
                votes.append(prior.get(tuple(item),0)-int(common.get(key,{}).get(r["family"])==item))
            a,b=votes
            r['typical']='none' if a+b==0 else 'tie' if a==b else 'same' if a>b else 'reverse'
            r['orientation']=votes


def evaluate(rows):
    result={}
    for p in PANELS:
        here=[r for r in rows if r['panel']==p]
        section={}
        for rule in RULES:
            sel=[r for r in here if r['rule']==rule and r.get('eligible',True)]
            votes=[r for r in sel if r['status']=='vote']
            family=[r for r in sel if r['status'] in ('vote','duplicate')]
            allrows=[r for r in sel if r['status']!='seen']
            group=section[rule]=dict(unique=counts(votes,rule),family=counts(family,rule),all=counts(allrows,rule))
            if rule in ('from','between'):
                group.update({lang:counts([r for r in votes if r['language']==lang],rule) for lang in ('ar','fa')})
            if rule in ("rolling","opening"):
                table=Counter()
                for r in family:
                    if unordered(r)!=tuple(sorted((A,B))):
                        continue
                    label='AB' if r["A"]==list(A) else 'BA'
                    post=label if r['repeat'] else label[::-1] if r["mirror"] else 'other'
                    table[label+'.'+post+'.'+('address' if r["address"] else 'elsewhere')]+=1
                group["two_pairs"]=table
        match={}
        for rule in ("from","between"):
            match[rule]={unordered(r):r for r in here if r["rule"]==rule and r["status"]=="vote"}
        section["matched"]=[[match["from"][k]["id"],match["between"][k]["id"]] for k in sorted(set(match["from"])&set(match["between"]))]
        result[p]=section
    return result


def open_answers(data,dest):
    meta=load(dest/'seal.json')
    raw=gzip.decompress((dest/'before.jsonl.gz').read_bytes())
    assert digest(raw)==meta['sha256'] and meta['inputs']==stages()
    rows=[json.loads(l) for l in raw.splitlines()]
    assert len(rows)==meta["rows"]
    work=defaultdict(list)
    for r in rows:
        work[r['panel'],r['pin'],r['seg']].append(r)
    keys={(a,b) for a,b,c in work}
    numbers=Counter()
    for lab,pin,g,paras in streams(*data):
        numbers[lab]+=1
        if (lab,pin) in keys:
            for m,seg in enumerate(pieces(paras),1):
                tasks=work.pop((lab,pin,m),[])
                if tasks:
                    w=block(seg)
                    ps=list(pairs(w))
                    for r in tasks:
                        assert r['family']==g
                        obs=trial(seg,ps,w,r)
                        assert not (set(obs)&r.keys())
                        r.update(obs)
    assert numbers==COUNT and not work
    rivals(rows)
    assign_order(rows)
    res=evaluate(rows)
    payload=lines(rows)
    writegz(dest/'after.jsonl.gz',payload)
    ok=all(res[x]['book']['unique']['meets'] for x in ('BB','BH'))
    put(dest/'results.json',encoded(dict(panels=res,sha256=digest(payload),before=digest(raw),meets=ok)))
    print('book test',ok)
    for p in PANELS:
        v=res[p]
        print(p,'book and wider',[ (v[r]['unique']['n'],v[r]['unique']['correct']) for r in RULES[:2]],
               'AB.., BA, AB',[(v[r]['unique']['n'],v[r]['unique']['mirror'],v[r]['unique']['repeat']) for r in RULES[2:4]])


def examples():
    def run(t,name='book'):
        ans=[]
        seen=set()
        offset=0
        for seg in pieces([(1,t)]):
            w=block(seg)
            cnt=Counter()
            ps=list(pairs(w))
            choices=list(title_tasks(w,ps,cnt,deque(),seen,offset,set()))
            choices.extend(endpoints(seg,w,cnt))
            choices.extend(pronouns(w,cnt))
            for rule,j,d in choices:
                if name==rule:
                    task=dict(rule=rule,cut=position(seg,j),**d)
                    ans.append(dict(**task,**trial(seg,ps,w,task)))
            offset+=len(w)
        return ans
    pre="هو الابهى الله لا اله الا هو العزيز المحبوب ثم هو المهيمن القيوم وانه لكتاب من الله "
    post="المهيمن القيوم الي الله العزيز المحبوب"
    for marker in ("كتاب","لكتاب","الكتاب"):
        text=pre.replace("لكتاب",marker)+post
        for r in ('book','wider'):
            assert run(text,r)[0]['correct']
            assert len(run(text,r)[0]['calls'])==6
        for r in ('opening','rolling'):
            row=run(text,r)[0]
            assert row['mirror'] and row['address']
    assert run(pre)[0]['trunc'] and not run(pre)[0]['correct']
    assert run(pre)[0]['calls']==run(pre+post)[0]['calls']
    assert run(pre+post.replace("الي","ثم"))[0]['middle'] is False
    assert not run(pre+"... "+post)[0]['correct']
    assert not run(pre.replace("ثم"," ... ")+post)[0]["eligible"]
    assert not run(pre.replace("ثم","الحكيم ثم")+post)[0]["eligible"]
    assert not run(pre.replace("ثم","هو المهيمن القيوم ثم")+post)[0]["eligible"]
    assert not run(pre.replace("ثم"," ثم"*120)+post)[0]["eligible"]
    trend='من الليل الي النهار'
    test='الليل و النهار '
    assert run(test+trend,'from')[0]['correct']
    assert run(test+trend,'from')[0]['order']=='same'
    r=run(test+'من النهار الي','from')[0]
    assert not r['present'] and r['order']=='reverse' and r['call']=='الليل'
    assert run(test+'بين النهار والليل','between')[0]['correct']
    assert not run(test+'بين النهار الليل','between')[0]['correct']
    assert run("امروز و ديروز از ديروز به امروز","from")[0]['correct']
    assert not run("امروز وديروز از ديروز به امروز","from")
    assert not run(test+" ... "+trend,"from")
    assert not run(test+' ثم'*99+' '+trend,'from')
    assert run(test+' ثم'*98+' '+trend,'from')[0]['correct']
    assert run("من عندي الي قلبك هدية مني اليك","with")[0]['correct']
    assert run("من عندي الي قلبك هدية مني اليك","with")[0]['gift']
    assert not run("من عندي الي قلبك مني مني اليك","with")[0]['correct']
    assert run("مني اليك","without")[0]['correct']
    assert not run('من '+'ثم '*9+'الي مني اليك','with')
    assert sign(5,1)==7/64
    print('Both directions, ordinary and reversed, Persian spacing, interrupted and truncated examples passed.')


if __name__=="__main__":
    examples()
    if len(sys.argv)>1:
        assert len(sys.argv)==6 and __debug__
        {'freeze':freeze,'open':open_answers}[sys.argv[1]](list(map(Path,sys.argv[2:5])),Path(sys.argv[5]))
