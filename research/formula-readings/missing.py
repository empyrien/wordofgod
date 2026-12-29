"""Can independent left and right contexts restore a printed word?
python3 -B missing.py RAW OUT
Every target word is hidden together with its whole paragraph or prayer.
"""
from measure import write,primary,sys,Path,Counter,defaultdict,fold
from functools import lru_cache
from csv import DictReader


FORM=tuple('بسم الله الرحمن الرحيم'.split())
B='BB00009'


def chapters(paras):
    out=[]
    for p,w in paras:
        if tuple(w)==FORM:
            out.append((p,[]))
        else:out[-1][1].extend(w)
    assert len(out)==309
    return out


def strip(x):
    return x[1:] if len(x)>1 and x[0]=='و' else x


def source(w,j,n,m,loose=False):
    l=tuple(w[j-n:j]) if j>=n else ()
    r=tuple(w[j+1:j+1+m]) if j+m<len(w) else ()
    if loose and l:l=(strip(l[0]),)+l[1:]
    return l,r


def supplies(occ,exclude,veto):
    cnt=Counter()
    ids={}
    for p,x,v in occ:
        if p==exclude or v==veto:continue
        cnt[x]+=1
        if x not in ids:ids[x]=p
        elif ids[x]!=p:ids[x]=None
    return cnt,ids


def choose(lhs,rhs):
    left,li=lhs
    right,ri=rhs
    if not left or not right:return set()
    if len(li)>len(ri):li,ri=ri,li
    return {x for x in li if x in ri and (li[x] is None or li[x]!=ri[x])}


def mode(t):
    return min(t,key=lambda s:(-t[s],s))


def build(paras,loose):
    before=defaultdict(list)
    after=defaultdict(list)
    triples={}
    for p,w in paras:
        for j,x in enumerate(w):
            a,b=source(w,j,2,2,loose)
            if a:before[a].append((p,x,b))
            if b:after[b].append((p,x,a))
            if j and j+1<len(w):
                triple=(w[j-1],x,w[j+1])
                if triple in triples and triples[triple]!=p:triples[triple]=None
                else:triples[triple]=p
    return before,after,triples


def mask(work,paras,loose):
    before,after,tri=build(paras,loose)
    reg=defaultdict(Counter)
    decisions=[]
    @lru_cache(3072)
    def voter(side,k,p,opp):
        return supplies((before if side=='l' else after)[k],p,opp)
    for p,w in paras:
        prompts={}
        varied=set()
        for j in range(2,len(w)-2):
            a,b=source(w,j,2,2,loose)
            if (a,b) not in prompts:prompts[a,b]=j
            elif w[j]!=w[prompts[a,b]]:varied.add((a,b))
        for (a,b),j in prompts.items():
            x=w[j]
            seen=tri[a[-1],x,b[0]]!=p
            variable=(a,b) in varied
            options={'all'}
            if not seen:options.add('unseen')
            if not variable:
                options.add('stable')
                if not seen:options.add('stable_unseen')
            def bump(label):
                for opt in options:reg[opt][label]+=1
            bump('eligible')
            if len(before[a])==1 or len(after[b])==1:continue
            l=voter('l',a,p,b)
            if not l[0]:continue
            r=voter('r',b,p,a)
            if not r[0]:continue
            bump('sides')
            if len(l[0])==1:bump('left_only_one')
            if len(r[0])==1:bump('right_only_one')
            jointly=choose(l,r)
            if len(jointly)!=1:
                bump('multi' if jointly else 'no_common')
                continue
            answer=next(iter(jointly))
            unique=min(len(l[0]),len(r[0]))>1
            fields=['lone']
            if unique:fields.append('precise')
            assessments={'correct':answer==x,'left':mode(l[0])==x,'right':mode(r[0])==x,
                         'pooled':mode(l[0]+r[0])==x}
            for k in fields:
                bump(k)
                for label,passed in assessments.items():
                    if passed:bump(k+'_'+label)
            if not loose and unique:
                # One row per resolved prompt. Publish coordinates only.
                decisions.append(dict(work=work,p=p,j=j+1,nl=len(l[0]),nr=len(r[0]),
                     seen=int(seen),varied=int(variable),**{k:int(v)for k,v in assessments.items()}))
    voter.cache_clear()
    return reg,decisions


def allowed(raw):
    meta=list(DictReader((raw/'records.csv').open()))
    chosen={}
    for r in sorted(meta,key=lambda z:(-int(z['words']),z['pin'])):
        if int(r['words'])>=2000 and int(r['paragraphs'])>=20:
            if r['pin'][:2] in ('AB','BB','BH'):
                chosen.setdefault(r['family'],r['pin'])
    return set(chosen.values())


def experiments(raw,out):
    ids=allowed(raw)
    assert B in ids
    trials=[];summaries=defaultdict(Counter);dec=[]
    for h,f,lang,ps in primary(raw):
        if h not in ids:continue
        assert sum(map(lambda e:len(e[1]),ps))>=2000 and len(ps)>=20
        group=h if h==B else h[:2]
        for loose in [0,1]:
            reg,rows=mask(h,chapters(ps) if h==B else ps,loose)
            for opt,c in sorted(reg.items()):
                summaries[group,lang,loose,opt].update(c)
                summaries[group,lang,loose,opt]['works']+=1
                trials.append(dict(work=h,family=f,lang=lang,loose=loose,slice=opt,**c))
            dec.extend(rows)
    def fill(rows):
        keys=sorted(set(k for row in rows for k in row))
        return [{k:r.get(k,0)for k in keys} for r in rows]
    rows=[dict(group=g,lang=l,loose=u,slice=s,**c)for (g,l,u,s),c in sorted(summaries.items())]
    write(out/'missing-works.csv',fill(trials))
    write(out/'missing-summary.csv',fill(rows))
    write(out/'missing-locations.csv',dec)
    print(len(ids),len(trials),len(rows),len(dec))

LEAD=tuple('جاهدوا في سبيل الله'.split())
TAIL=tuple('لعلكم تفلحون انما المومنون'.split())


def example(raw,out):
    anchors=defaultdict(list)
    keys=['Spirit','other-BB','BH','AB']
    for h,_,_,ps in primary(raw):
        group=keys[0] if h==B else 'other-BB' if h[:2]=='BB' else h[:2]
        for p,w in chapters(ps) if h==B else ps:
            for j,x in enumerate(w):
                if (not j or w[j-1]!=LEAD[-1]) and (j+1==len(w) or w[j+1]!=TAIL[0]):continue
                left=tuple(w[max(0,j-4):j])
                right=tuple(w[j+1:j+5])
                if j and w[j-1]==LEAD[-1]:
                    anchors[group,'L'].append(((h,p),x,left,right))
                if j+1<len(w) and w[j+1]==TAIL[0]:
                    anchors[group,'R'].append(((h,p),x,left,right))
    rows=[];words=[]
    for group in keys:
        for loose in [0,1]:
            for n in range(1,5):
                for m in range(1,5):
                    def equal(a):
                        if len(a)<n:return False
                        return a[-n:]==LEAD[-n:] or (loose and
                            strip(a[-n])==LEAD[-n] and a[len(a)-n+1:]==LEAD[5-n:])
                    ls=[(u,x)for u,x,l,r in anchors[group,'L']if equal(l) and r[:m]!=TAIL[:m]]
                    rs=[(u,x)for u,x,l,r in anchors[group,'R']if r[:m]==TAIL[:m] and not equal(l)]
                    def gather(q):return supplies(((u,x,None)for u,x in q),-1,1)
                    l=gather(ls);r=gather(rs)
                    joint=choose(l,r)
                    tag=dict(source=group,loose=loose,n=n,m=m)
                    rows.append(dict(**tag,left=len(l[0]),right=len(r[0]),shared=len(joint),
                        includes=int('بالعدل'in joint),single=int(joint=={'بالعدل'})))
                    if group=='Spirit':
                        for x in sorted(l[0].keys()|r[0].keys()):
                            words.append(dict(**tag,word=x,left=l[0][x],right=r[0][x],both=int(x in joint)))
                    elif n>=2 and m>=2:
                        for x in sorted(joint):
                            words.append(dict(**tag,word=x,left=l[0][x],right=r[0][x],both=1))
    write(out/'missing-example.csv',rows)
    write(out/'missing-choices.csv',words)


def check():
    assert fold('إنّما')==TAIL[2] and fold('المؤمنون')==TAIL[3]
    p=['m n x a b','m n v c d','m n x c f','o g x a b','q r z a b']
    unit=lambda s:[(i,t.split())for i,t in enumerate(s)]
    reg,rows=mask('toy',unit(p),False)
    assert rows==[dict(work='toy',p=0,j=3,nl=2,nr=2,seen=0,varied=0,
                  correct=1,left=0,right=1,pooled=1)]
    assert not mask('toy',unit(p[:1]+['m n x a b','m n y a b']),False)[0]['all']['lone']
    assert not mask('toy',unit(p[:1]+['m n x f q u j x a b']),False)[0]['all']['lone']


if __name__=='__main__':
    check()
    a,o=map(Path,sys.argv[1:])
    example(a,o)
    experiments(a,o)
