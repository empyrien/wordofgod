"""Spacing, common idiom and additional parallels. All checks are exploratory."""
from interleave import *


def audit_letters(Q,source,d):
    index=defaultdict(list)
    chapters={n:''.join(w) for n,w in Q.items()}
    exclude={source[i:i+d] for i in range(len(source)-d+1)}
    t=chapters[101]
    keys={t[i:i+d] for i in range(len(t)-d+1)}-exclude
    for n,s in chapters.items():
        for i in range(len(s)-d+1):
            g=s[i:i+d]
            if g in keys:index[g].append((n,i))
    hits=defaultdict(list)
    for occ in index.values():
        if len(occ)!=2:continue
        (n,j),(m,i)=occ
        if n in (17,96) and m==101:hits[n,j-i].append(i)
    spans=[]
    for (n,shift),starts in hits.items():
        end=-1
        for i in sorted(starts):
            if i>end:
                entry=[i+1,i+1+shift,d,n]
                spans.append(entry)
            else:entry[2]=i+d-entry[0]+1
            end=i+d
    spans.sort()
    cover={k:set() for k in (17,96)}
    last={}
    inv=0
    repeat=0
    for i,j,w,n in spans:
        cover[n].update(range(i,i+w))
        if n in last:
            a,h=last[n]
            inv+=int(j<a)
            repeat+=max(0,a+h-j)
        last[n]=(j,w)
    return dict(runs=sum(1 for _,g in groupby(spans,key=lambda t:t[-1])),spans=spans,letters=len(t),
                coverage=[len(cover[k]) for k in (17,96)],overlap=len(cover[17]&cover[96]),
                reversed_starts=inv,source_overlap=repeat)


def audit_words(Q,src,folder):
    # Check all consecutive subwindows of each retained six against every other work.
    pairs=json.loads((HERE/'alternations.json').read_text())['QA6']['focus'][0]['spans']
    keep=[]
    for (i,j,size,n) in pairs:
        n=int(n)
        for a in range(size-5):
            g=tuple(Q[101][i+a-1:i+a+5])
            assert tuple(Q[n][j+a-1:j+a+5])==g
            keep.append((i+a,j+a,n,g))
    potential={g[k:k+d] for i,j,n,g in keep for d in (4,5,6) for k in range(7-d)}
    refs=defaultdict(set)
    def inspect(w,pin):
        for d in (4,5,6):
            for g,i in windows(w,d):
                if g in potential:refs[g].add(pin)
    inspect(src,'Q')
    for n,w in Q.items():inspect(w,str(n))
    for pin,meta,raw in records(folder):
        if pin=='BB00002':continue
        if not pin.startswith(('BH','BB')):continue
        inspect([t for s in paragraphs(raw) for t in tokens(s)],pin)
    def result(rule):
        rows=[(i,j,n) for i,j,n,g in keep if rule(n,g)]
        cov=Counter()
        prev={}
        bad=[]
        groups=[]
        for n,t in groupby(rows,key=lambda r:r[-1]):
            v=list(t)
            width=len({a for i,j,_ in v for a in range(i,i+6)})
            cov[n]+=width
            groups.append([n,v[0][0],v[-1][0]+5,width])
            for i,j,_ in v:
                if j<=prev.get(n,0):bad.append([i,j,n])
                prev[n]=j
        return dict(windows=len(rows),groups=groups,coverage=[cov[n] for n in (17,96)],backward=bad)
    # Coalesced spans may bridge a window that occurred three or more times.
    # Reapply the original frequency cut before testing additional filters.
    freq=Counter(g for w in Q.values() for g,_ in windows(w,6))
    keep=[(i,j,n,g) for i,j,n,g in keep if freq[g]==2 and 'Q' not in refs[g]]
    out=dict(full=result(lambda n,g:True))
    for d in (4,5,6):
        out['exclusive'+str(d)]=result(lambda n,g:all(refs[g[k:k+d]]<={'101',str(n)} for k in range(7-d)))
        out['noQ'+str(d)]=result(lambda n,g:all('Q' not in refs[g[k:k+d]] for k in range(7-d)))
    out['elsewhere']=[dict(at=i,other=n,where=sorted(refs[g]-{'101',str(n)})) for i,j,n,g in keep if refs[g]-{'101',str(n)}]
    out['stock']=[dict(words=' '.join(g),inQA=sorted(int(s) for s in v if s.isdigit()),records=sum(s.startswith('B') for s in v))
                  for g,v in sorted(refs.items()) if len(g)>=4 and ' '.join(g) in 'الامر وقد كان الامر في ام الكتاب']
    return out


if __name__=='__main__':
    folder,q,write=cli()
    Q={n:w for n,w,p in qa(folder)}
    src=[t for verse in q.values() for t in verse]
    r=dict(letters={str(d):audit_letters(Q,''.join(src),d) for d in (30,35,40)},words=audit_words(Q,src,folder))
    save('sensitivity.json',r,write)
