"""Word-level exclusion audit of every possible new unit. See three-plan.md.
python3 -B wordcheck.py PREP OUT
"""
from census import *


def maximal(tokens,targets,n):
    index=defaultdict(list)
    for key,t in targets.items():
        for i in range(len(t)-n+1):index[tuple(t[i:i+n])].append((key,i))
    for kind,works in tokens:
        for k,words in works:
            found=defaultdict(list)
            for j in range(len(words)-n+1):
                hit=index.get(tuple(words[j:j+n]))
                if hit:
                    for u,i in hit:
                        t=targets[u]
                        if i and j and t[i-1]==words[j-1]:continue
                        z=n
                        while i+z<len(t) and j+z<len(words) and t[i+z]==words[j+z]:z+=1
                        found[u].append((i,j,z))
            for u,z in found.items():yield kind,k,u,words,z


def near(a,b,hits):
    """A 30-word match with ≤4 edits must have a run of ≥ceil(26/5)=6."""
    windows=defaultdict(list)
    for i,j,z in hits:
        for s in range(max(0,i-24),min(len(a)-30,i+z-6)+1):
            at=j+s-i
            windows[s].append((max(0,at-4),min(len(b),at+34)))
    out=[]
    for s,region in sorted(windows.items()):
        best=min((align(a[s:s+30],b[l:r])[0],l,r) for l,r in union(region))
        if best[0]<=4:
            l,r=best[1:]
            cost,end=align(a[s:s+30],b[l:r])
            end+=l
            cost2,start=align(a[s:s+30][::-1],b[l:end][::-1])
            assert cost==cost2
            out.append((cost,s,end-start,end))
    return out


def interval(q,w):
    if not q or not w:return 0,0,0
    cost,stop=align(q,w)
    c,n=align(q[::-1],w[:stop][::-1])
    assert c==cost
    return stop-n,stop,round(1-cost/len(q),6)


THREE=['BH10901','BH10839','BH11422']


def triad(prep,w,refs):
    # Recover headers, bodies and intervening material in each physical stretch.
    p=[(60,10519),(10519,21199),(21207,40918)]
    records={k:v for k,v in corpus(prep,'records') if k in THREE}
    rows=[]
    for g,(s,t) in enumerate(p,1):
        b,cum=arrays(w[s:t])
        previous=0
        for k in THREE:
            a=''.join(records[k])
            i,j,f=interval(a,b)
            # Starts of distinct members can overlap at repeated letters in a shorter copy.
            # Preserve the signed gap, including the two-letter collision in copy one.
            assert f>=0.60
            left=s+bisect_right(cum,i)-1
            right=s+bisect_left(cum,j)
            snippet=w[max(s,left-3):min(t,right+3)]
            wi,wj,wf=interval(records[k],snippet)
            base=max(s,left-3)
            rows.append(dict(copy=g,id=k,words=len(records[k]),page=refs[bisect_right(refs,(left,100000))-1][1],
                        end_page=refs[bisect_right(refs,(right-1,100000))-1][1],letters=len(a),
                        letter_start=i,letter_end=j,source_base=s,near_word_start=left,near_word_end=right,
                        letter_similarity=f,word_start=wi+base,word_end=wj+base,word_similarity=wf,
                        gap_letters=i-previous if previous else ''))
            previous=j
    return rows


def audit(prep,out):
    w,refs=text84(prep)
    d={r['unit']:r for r in read(out/'inventory.csv') if r['check']=='1'}
    targets={u:w[int(r['start']):int(r['end'])] for u,r in d.items()}
    tokens=[('PI',corpus(prep,'records')),
            ('companion',((k,v) for k,v in corpus(prep,'witnesses') if k!='84'))]
    df=Counter()
    rows=[]
    slot=defaultdict(list)
    for kind,k,u,words,z in maximal(tokens,targets,6):
        a=targets[u]
        t=near(a,words,z)
        run=max(z,key=lambda r:r[2])
        if run[2]<7 and not t:continue
        grams={(tuple(a[p:p+7])) for i,j,n in z for p in range(i,i+n-6)}
        who=len(rows)
        for g in grams:slot[(kind,k)].append((g,who))
        r=dict(unit=u,source=kind,id=k,words=len(a),other_words=len(words),max_run=run[2],
                    in_unit=run[0],in_source=run[1],runs21=int(run[2]>=21),shared7=len(grams),
                    rare7=0,near30=len(t),near_start='',near_stop='',edits='',other_start='',other_stop='')
        if t:
            cost,i,j,end=min(t)
            r.update(near_start=i,near_stop=i+30,edits=cost,other_start=j,other_stop=end)
        rows.append(r)
    for items in slot.values():df.update({g for g,i in items})
    for items in slot.values():
        for g,i in items:rows[i]['rare7']+=int(df[g]<=24)
    return rows,triad(prep,w,refs)


def synthetic():
    a=list(map(str,range(30)))
    b=[x if i%6 else 'gap' for i,x in enumerate(a)]
    b[0]=a[0]
    u={'1':a}
    src=[('test',[('s',['once']+b)])]
    z=next(maximal(src,u,6))
    assert near(a,z[3],z[4])==[(4,0,1,31)]
    b=[*a[:9],*a[10:23],'gap','gap',*a[23:]]
    z=next(maximal([('test',[('s',b)])],u,6))
    assert near(a,z[3],z[4])==[(3,0,0,31)]
    assert not near(a,['gap']*30,[])


def main(prep,out):
    synthetic()
    r,y=audit(prep,out)
    save(out/'word-checks.csv',r)
    save(out/'three.csv',y)
    for x in r:
        if x['source']=='PI' and (x['runs21'] or x['near30'] or x['unit']=='679'):
            print(*(x[k] for k in ('unit','id','words','shared7','rare7','max_run','near30')))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
