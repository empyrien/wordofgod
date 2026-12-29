"""Build four blinded decks for the longest uninterrupted numerical runs.
python3 -B long.py RAW PRIVATE OUT
"""
from coverage import *
from bisect import bisect_right
from random import Random
from itertools import groupby

DIRECTIONS="""Read the following {n}-word lines in original Arabic script as they stand. They can be older Arabic, Persian, or mixed. Word spellings are normalized, with diacritics absent. It is fine if the outer edges are clipped from longer sentences. Does the whole line admit one connected, intelligible, syntactically plausible reading? Do not rearrange, change or skip words, insert anything inside, or replace an odd form with a familiar one. A list of topical words, or a shorter good phrase followed by a break, is insufficient.
For each ID reply in a single line with the ID, a space, a verdict (Y for a continuous reading, U for uncertain, N for broken), a space and at most 17 English words giving a concrete literal sense or an exact obstacle. No introduction. Treat rows independently. Do not consult other files or sources. There are {count} rows.
"""

def dataset(raw,tmp):
    db=np.load(tmp/'sites.npz')
    meta=list(csv.DictReader((tmp/'works.csv').open()))
    info=[(r['side'],r['pin'],r['family'],int(r['start']),int(r['end'])) for r in meta]
    vals,forms=alphabet(raw)
    return vals,forms,db['w'],info,db['site'],db['b']

def chains(vals,forms,w,info,site):
    runs={}
    for g,p,n,b,a,j,i in eligible_links(vals,forms,w,info,site):
        key=(g,p,n)
        if key not in runs or runs[key][-1]!=j:
            if len(runs.get(key,()))>=8:
                yield key,runs[key]
            runs[key]=[j]
        runs[key].append(i)
    for key,ix in runs.items():
        if len(ix)>=8:yield key,ix

def build(raw,tmp,out):
    vals,f,w,info,site,b=dataset(raw,tmp)
    doc={p:(g,s,t)for g,p,k,s,t in info}
    actual=sorted((key,ix) for key,ix in chains(vals,f,w,info,site) if key[0].startswith('BH'))
    assert len(actual)==23
    wanted={(g,w[doc[p][1]+i])for (g,p,n),ix in actual for i in ix[:8]}
    donors=defaultdict(list)
    for g,p,_,s,t in info:
        if g not in GROUPS[1:]:continue
        for i in np.flatnonzero(site[s:t])+s:
            if (g,w[i]) in wanted:donors[g,w[i]].append((p,int(i)))
    packs=[[]for _ in range(4)]
    origins=[]
    def locations(ii):
        return ' '.join(str(i+1) for i in ii)
    for (g,p,n),ix in actual:
        home,s,t=doc[p]
        assert home==g
        sites=[s+i for i in ix[:8]]
        m=[w[i]for i in sites]
        assert all(vals[j]==n for j in m)
        actual_pos=[i+1 for i in sites]
        seed=p+' '+str(n)+' '+locations(ix)
        rng=Random(int(digest('carry-on-'+seed),16))
        shuffled=actual_pos.copy()
        assert max(Counter(w[actual_pos]).values())<=6
        for _ in range(100000):
            rng.shuffle(shuffled)
            if sum(w[shuffled]!=w[actual_pos])>=4:break
        else:raise AssertionError('shuffle')
        matched=[]
        for wid in m:
            _,j=rng.choice([(q,a) for q,a in donors[g,wid] if q!=p])
            matched.append(j+1)
        avoid={i for j in sites for i in (j,j+1)}
        can=[i for i in range(s,t-7)
             if i+8<=b[bisect_right(b,i)] and not avoid.intersection(range(i,i+8))]
        ini=rng.choice(can)
        good=list(range(ini,ini+8))
        choices=[('proposed',actual_pos),('shuffled',shuffled),
                 ('same_markers',matched),('intact',good)]
        rng.shuffle(choices)
        for j,(condition,loc) in enumerate(choices):
            src=' '.join(f[w[a]]for a in loc)
            assert len(src.split())==8
            packs[j].append((digest(seed+' '+condition),condition,src,p,n,ix,loc,g))
    key=[]
    # IDs for stage 2 are unrelated to the IDs of stage 1. No reader sees the other stage.
    for k,pack in enumerate(packs,1):
        by_stage={}
        for n in (5,8):
            msgs=[DIRECTIONS.format(n=n,count=len(pack))]
            for j,(finger,cond,src,p,num,ix,loc,g) in enumerate(sorted(pack,key=lambda v:digest(str(n)+v[0])),1):
                token='T'+str(n)+str(k)+str(j).zfill(2)
                msgs.append(token+' '+' '.join(src.split()[:n]))
                by_stage[n,finger]=token
            (tmp/f'packet-{n}-{k}.txt').write_text('\n'.join(msgs)+'\n')
        for finger,cond,src,p,num,ix,loc,g in pack:
            key.append(dict(first=by_stage[5,finger],later=by_stage[8,finger],side=g,work=p,value=num,
                            markers=locations(ix[:8]),length=len(ix),condition=cond,
                            word_positions_global=locations(loc),text_sha256=digest(src)))
    assert len(set(row['first']for row in key))==len(key)==92
    assert len(set(row['later']for row in key))==92
    assert len(set(row['text_sha256']for row in key))==92
    save(out/'long-deck.csv',sorted(key,key=lambda row:row['first']))
    print('cards',len(key),Counter(q['side']for q in key if q['condition']=='proposed'))

if __name__=='__main__':
    build(*map(Path,sys.argv[1:]))
