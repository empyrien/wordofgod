"""Score only after saving forecasts. Do not use the delayed words in selection."""
from tails import HERE,Path,quran,GROUP,works,ordered,outcomes,sys,json,Counter
from math import comb

def comparison(rival):
    wins=sum(a>b for a,b in rival);losses=sum(a<b for a,b in rival)
    n=wins+losses
    p=sum(comb(n,i) for i in range(wins,n+1))/2**n
    return dict(wins=wins,losses=losses,upper=p,times_three=min(1,3*p))

def filtered(w,lo,hi,src):
    parts=set(zip(src,src[1:]))
    return [w[i] for i in range(lo,hi) if (w[i-1],w[i]) not in parts
            and (i+1==len(w) or (w[i],w[i+1]) not in parts)]

def score(f,q):
    dev=json.loads((HERE/'development.json').read_text())['locations']
    rows=json.loads((HERE/'forecast.json').read_text())['locations']
    groups=set();surahs=set()
    seen={(36,60),(76,9),(10,36),(10,42),(17,42),(48,23),(35,43),(44,5)}
    pairs=set()
    for row in dev:
        if len(row[8])==2:
            seen.add(tuple(row[3:5]));pairs.add(tuple(row[8]))
    texts={k:w for k,w,_ in works(f,False)}
    retained=[];results=[];seq=[];reason=Counter()
    for z,row in enumerate(rows,1):
        k,i,p,s,v,j,n,tag,pair=row
        w=texts[k]
        if len(pair)!=2:reason['abstain']+=1;continue
        sc=outcomes(row,w,q)
        results.append([z]+sc)
        if not sc[-1]:why='short'
        elif (s,v) in seen:why='exposed verse'
        elif tuple(pair) in pairs:why='used pair'
        elif GROUP[k] in groups:why='used group'
        elif s in surahs:why='used surah'
        else:
            why='kept'
            groups.add(GROUP[k]);surahs.add(s);pairs.add(tuple(pair))
            retained.append((z,row))
        reason[why]+=1
    for pos,(z,row) in enumerate(retained):
        k,i,p,s,v,j,n,tag,pair=row
        w=texts[k]
        after=filtered(w,i+8,i+56,q[s,v])
        before=filtered(w,i-n-56,i-n-8,q[s,v])
        alt=retained[(pos+1)%len(retained)][1]
        rival=filtered(w,i+8,i+56,q[tuple(alt[3:5])])
        seq.append([z,int(ordered(pair,after)),int(ordered(pair[::-1],after)),int(ordered(pair,before)),
                    int(ordered(alt[8],rival)) if len(retained)>1 else None])
    controls=[comparison([(t[1],t[i]) for t in seq]) for i in range(2,5 if len(retained)>1 else 4)]
    good=sum(t[1] for t in seq)>=7 and all(c['times_three']<=.01 for c in controls)
    assert all(t[1:3]==outcomes(rows[t[0]-1],texts[rows[t[0]-1][0]],q)[3:5] for t in seq)
    return dict(summary=dict(stages=reason,counts=list(map(sum,zip(*(r[1:] for r in results)))),
                explicit=[r for r in results if rows[r[0]-1][7]],isolated=[r[0] for r in results if r[4]],
                controls=controls,passed=good),retained=seq,all_scores=results)

if __name__=='__main__':
    res=score(Path(sys.argv[1]),quran(sys.argv[2]))
    print(res['summary'])
    path=HERE/'scores.json'
    if '--create' in sys.argv:
        with path.open('x') as h:h.write(json.dumps(res,ensure_ascii=False,separators=(',',':'))+'\n')
    else:assert res==json.loads(path.read_text())
