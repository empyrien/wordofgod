"""Generate forward predictions without reading any continuation to decide whether to predict."""
from predict_pairs import *
manual={tuple(k.split()):v for k,v in [
    ('الا هو له',(10,186)),('علي وجهك ابواب',(26,55)),
    ('الي مقام',(14,24)),('و الثناء و',(6,63))]}
word={i+1:r[5] for i,r in enumerate(rows)}
unique={x[0][1]:x[0][0] for x in nouns.values() if len(x)==1}
def phrase(pair):
    return ('ال'+word[pair[0]],'و','ال'+word[pair[1]])
def continuation(w,i):
    t=list(w[i:i+3])
    if len(t)>1 and t[1].startswith('وال') and len(t[1])>3:
        t=[t[0],'و',t[1][1:]]
    return tuple(t)
def cues(w,i):
    # i is the one-based position at the end of the cue.
    for n in range(min(5,i-1),0,-1):yield tuple(w[i-n:i])
def fit(train):
    distinct=defaultdict(set); uses=Counter()
    for pin,n,w in train:
        for i in range(2,len(w)):
            a=bare(w[i])
            if a not in unique:continue
            z=frame(w,i+1,True)
            if not z or z[0] not in unique or z[0]==a:continue
            pair=tuple(sorted((unique[a],unique[z[0]])))
            for cue in cues(w,i):
                uses[cue,pair]+=1
                distinct[cue,pair].add(pin)
    cand=defaultdict(list)
    for (cue,pair),pins in distinct.items():
        if len(pins)>=5:cand[cue].append(pair)
    counts=Counter()
    examples=defaultdict(Counter)
    for _,_,w in train:
        for i in range(2,len(w)+1):
            for cue in cues(w,i):
                if cue in cand or cue in manual:
                    counts[cue]+=1
                    cont=continuation(w,i)
                    if len(cont)==3:examples[cue][cont]+=1
    model={}
    for cue,pairs in cand.items():
        pair=min(pairs,key=lambda x:(-uses[cue,x],x))
        if uses[cue,pair]*5>=counts[cue]:model[cue]=pair
    data=[]
    for k,d in (('manual',manual),('learned',model)):
        for cue,pair in sorted(d.items()):
            c=examples[cue]
            base=min(c,key=lambda x:(-c[x],x)) if c else ()
            data.append(dict(arm=k,cue=' '.join(cue),rows=list(pair),guess=list(phrase(pair)),
                        total=counts[cue],distinct=len(distinct[cue,pair]),
                        forward=c[phrase(pair)],backward=c[phrase(pair[::-1])],
                        baseline=list(base),common=c[base]))
    return data
def sets(folder):
    db=read(folder)
    train=list(eligible(db,False))
    db[0].update(digest(' '.join(w)) for _,_,w in train)
    return train,eligible(db,True)
def forecast(folder):
    train,test=sets(folder)
    rules=fit(train)
    mapping={(r['arm'],tuple(r['cue'].split())):idx for idx,r in enumerate(rules)}
    cases=[];ids=set();npars=0
    for pin,n,w in test:
        ids.add(pin);npars+=1
        for i in range(2,len(w)+1):
            learned=False
            for cue in cues(w,i):
                for arm in ['manual','learned']:
                    if arm=='learned' and learned:continue
                    if (arm,cue) in mapping:
                        idx=mapping[arm,cue]
                        cases.append([pin,n,i,idx])
                        if arm=='learned':learned=True
    return dict(records=len(ids),paragraphs=npars,rules=rules,cases=cases)
if __name__=='__main__':
    data=forecast(Path(sys.argv[1]))
    archive(HERE/'reserve-forecasts.json',data)
    print(data['records'],data['paragraphs'],len(data['rules']))
    for i,r in enumerate(data['rules'][:16]):print(i,r,sum(x[-1]==i for x in data['cases']))
    print('first cases',data['cases'][:8])
