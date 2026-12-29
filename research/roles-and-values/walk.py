"""Compare grammatical requests and number-guided readings.
python3 -B walk.py RAW UD PANEL OUT
The first 6 words alone rank openings.
"""
from observations import (tagsets,alphabet,records,LANGS,works,read,core,half,dump,write,
                          Path,sys,Counter,defaultdict,key,HERE)
from transfer import Panel,coefficients,np
from stream import Aid,sign,Random
from bisect import bisect_right

DIRECT={'selected':(245,306),'exchanged':(306,245),'nine':(9,19),'nineteen':(19,9)}
RANKED=['rank','opposite','remapped','ordinary','shuffle']


def want(raw,labels):
    needs={}
    for language in LANGS:
        counts=defaultdict(Counter)
        grand=Counter()
        for h,_,l,b,w in records(raw,('AB',)):
            if l!=language:continue
            a=0
            for end in b:
                for j in range(a,end-1):
                    y=labels[l][w[j+1]]
                    if y in 'NV':
                        counts[w[j]][y]+=1
                        grand[y]+=1
                a=end
        assert min(grand.values())>0
        result=needs[language]={}
        for t,row in counts.items():
            diff=row['N']*grand['V']-row['V']*grand['N']
            if diff:result[t]='N' if diff>0 else 'V'
    return needs


def request(needs,word,previous):
    return needs.get(word,'N' if previous!='N' else 'V')


def predictors(raw,panel,v,forms):
    p=Panel(raw,panel)
    gen=np.random.default_rng(915361)
    k,m=coefficients([t if n>0 else '' for n,t in zip(v[1:],forms[1:])])
    true_append=k@m
    valid=np.array(v[1:])>0
    assert np.array_equal(true_append[valid],np.array(v[1:])[valid])
    weights=np.r_[gen.permutation(m[:9]),gen.permutation(m[9:18]),gen.permutation(m[18:])]
    remapped=np.r_[-1,np.where(valid,k@weights,-1)]
    alt=p.change('letters',np.random.default_rng(915361))
    assert np.array_equal(alt[p.inverse],remapped[p.w])
    result={}
    devcores={core(forms[i]) for i in p.w[p.D]}
    allowed={i for i,t in enumerate(forms) if v[i]>0 and half(t)=='B' and core(t) not in devcores}
    for which,values,groups in [('rank',v,p.number),('remapped',remapped.tolist(),alt)]:
        support=np.bincount(groups[p.U])
        dev=groups[p.inverse[p.D]]
        mu=np.array([np.bincount(dev,weights=a[p.D]) for a in p.dy])
        mu=mu/(10+np.bincount(dev))
        keep={i for i in allowed if values[i]<len(support) and support[values[i]]>=5}
        result[which]={i:(int(values[i]),*[round(x,12) for x in mu[:,values[i]].tolist()]) for i in keep}
    result['opposite']={i:(a,c,b) for i,(a,b,c) in result['rank'].items()}
    return result


def direct(w,eligible,v,need,pair):
    pos=[0]
    req=[]
    j=1
    markers=[]
    while len(pos)<18:
        r=request(need,w[pos[-1]],req[-1] if req else '')
        goal=pair[int(r=='V')]
        while j<len(w)-1 and (not eligible[j] or v[w[j]]!=goal):j+=1
        if j>=len(w)-1:break
        pos.append(j+1)
        req.append(r)
        markers.append(goal)
        j+=2
    return pos,req,markers


def walk(w,eligible,need,table):
    # Access odd 0-based positions only to create the queue, never potential answers.
    candidates=[(j,table[w[j]]) for j in range(1,len(w)-1,2) if eligible[j] and w[j] in table]
    head=0
    pos=[0]
    req=[]
    markers=[]
    while head<len(candidates) and len(pos)<18:
        r=request(need,w[pos[-1]],req[-1] if req else '')
        k=1+int(r=='V')
        best=max(range(head,min(head+19,len(candidates))),key=lambda q:candidates[q][1][k])
        j,row=candidates[best]
        markers.append(row[0])
        req.append(r)
        pos.append(j+1)
        head=best+1
    return pos,req,markers


def checks():
    idx=[1]*12
    w=[1,4,2,4,3,1,2,4,3,1,2,4]
    need={1:'N',2:'V'}
    lookup={4:(19,.6,.1),1:(9,.1,.7)}
    assert direct(w,idx,[0,9,10,20,19],need,(19,9))[0]==[0,2,6,10]
    assert walk(w,idx,need,lookup)==([0,2,6,10],['N','V','V'],[19,9,9])
    w[4]=1
    assert walk(w,idx,need,lookup)[0]==[0,2,6,10]
    idx[1]=0
    assert walk(w,idx,need,lookup)[0][:2]==[0,4]
    assert request(need,7,'N')=='V' and request(need,7,'')=='N'


def ends(w,b):
    valid=bytearray([1])*len(w)
    for j in b:
        if j>0:valid[j-1]=0
    return valid


def run(raw,ud,panel,out):
    checks()
    v,f=alphabet(raw)
    method=predictors(raw,panel,v,f)
    labs=tagsets(ud,f)
    needs=want(raw,labs)
    aid=Aid(raw,len(f)-1)
    rows=[]
    ranked=defaultdict(list)
    status=defaultdict(Counter)
    comparisons=defaultdict(list)
    coverage=defaultdict(Counter)
    for split,h,l,b,w in works(raw):
        if split=='D' or l not in LANGS or not w:continue
        who=h[:2]
        t=labs[l]
        need=needs[l]
        eligible=ends(w,b)
        c=coverage[who+'_'+l]
        for j in range(len(w)-1):
            if not eligible[j]:continue
            c['available']+=1
            if w[j] in need:
                c['known']+=1
                ans=t[w[j+1]]
                r=need[w[j]]
                if ans in 'NV':c[r+ans]+=1
        streams={k:direct(w,eligible,v,need,pair) for k,pair in DIRECT.items()}
        for k,table in method.items():
            streams[k]=walk(w,eligible,need,table)
        pp=streams['rank'][0]
        shuffled=pp[1:]
        Random('right19'+h).shuffle(shuffled)
        for k,pos in [('ordinary',list(range(min(len(w),18)))),('shuffle',[0]+shuffled)]:
            req=[]
            for j in pos[:-1]:req.append(request(need,w[j],req[-1] if req else ''))
            streams[k]=(pos,req,[])
        common=all(len(streams[k][0])>=12 for k in RANKED)
        scores={}
        for k,(pos,req,num) in streams.items():
            a=who+'_'+k
            stat=status[a]
            n=len(pos)
            assert len(req)==n-1
            if k not in ('ordinary','shuffle'):
                assert len(num)==len(req) and all(y-x>=2 for x,y in zip(pos,pos[1:]))
                assert all(eligible[j-1] for j in pos[1:])
            kept=n>=12 and (k in DIRECT or common)
            x=[w[j] for j in pos]
            marks=[t[i] for i in x[1:]]
            hit=sum(r==z for r,z in zip(req,marks))
            stat.update(dict(n=1,six=int(n>=6),twelve=int(n>=12),eighteen=int(n>=18),
                             kept=int(kept),requests=len(req),matched=hit,known=sum(y in 'NV' for y in marks),
                             requestedN=req.count('N'),requestedV=req.count('V')))
            ss=[aid.total(x[j:j+6]) if n>=j+6 else '' for j in [0,6,12]]
            scores[k]=ss
            rows.append([h,l,k,n,int(kept),' '.join(str(i+1) for i in pos),''.join(req),
                         ' '.join(map(str,num)),''.join(marks),hit,*ss])
            if kept:ranked[who,k].append((-ss[0],h))
        if common:
            for k in RANKED[1:]:
                for j in (0,1):
                    comparisons[who+'_'+k+'_'+str(1+6*j)].append(scores['rank'][j]-scores[k][j])
    out.mkdir()
    chosen=[]
    for (a,k),q in sorted(ranked.items()):
        for z,h in sorted(q)[:4 if k in DIRECT else 8]:chosen.append([h,k,-z])
    write(out,'paths','work lang rule count kept one_based_words requests marker_values labels hits first second third',rows)
    write(out,'shortlist','work rule first',chosen)
    data=dict(counts=status,preferences=coverage,comparisons={k:sign(q) for k,q in comparisons.items()})
    dump(out/'summary.json',data)
    print('Kept, achieve 6, 12, 18, total')
    for a,d in sorted(status.items()):
        print(a,d['kept'],d['six'],d['twelve'],d['eighteen'],d['n'])


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    run(*(Path(p) for p in sys.argv[1:]))
