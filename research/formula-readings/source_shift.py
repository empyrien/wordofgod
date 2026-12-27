"""Find changes of parallel inside one paragraph. Read source-shift-plan.md.
python3 -B source_shift.py COLLECTION RAW PUBLISHED_XHTML OUT
"""
from xml.etree import ElementTree as ET
from collections import defaultdict,Counter
from itertools import permutations,groupby
from pathlib import Path
from hashlib import sha256
from random import Random
from bisect import bisect_left
import numpy as np
import sys,re,csv,time
from physician import inv,base,save
K=12
START=time.monotonic()
def log(*a):print(round(time.monotonic()-START,1),*a,flush=True)
def documents(collection,raw,brl,*,vocab=None):
    families={r['pin']:r['family']for r in csv.DictReader((raw/'records.csv').open())}
    first=defaultdict(set)
    for name,r in base(collection).items():
        for ref in re.findall(r'bahai[.]org/r/(\d+)[^>]*>BRL_DA#',r['Publications']):first[ref].add(name)
    names=[];para=[];fam=[];xref=[];flat=[];bounds=[0]
    word={} if vocab is None else vocab
    assert not word
    def add(k,f,tables,refs=()):
        loc=[]
        for ref,t in tables:
            a=len(flat)
            flat.extend(word.setdefault(x,len(word))for x in inv.normalize(t).split())
            if len(flat)!=a:loc.append((ref,a,len(flat)))
        if len(flat)==bounds[-1]:return
        para.append(loc);fam.append(f);names.append(k);bounds.append(len(flat))
        xref.append(sorted(set(p for r in refs for p in first[r]if p in families)))
    for pin,row,data in inv.records(collection,'BH'):
        add(pin,families[pin],[(str(i),p)for i,p in enumerate(inv.paragraphs(data),1)])
    assert len(names)==11658
    rawdata=brl.read_bytes()
    assert sha256(rawdata).hexdigest()=='238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7'
    def body(x):
        if x.get('class')=='cf':return
        if x.tag.endswith('}p'):
            ref=next(q.get('id')for q in x.iter()if q.get('class')=='sf')
            yield ref,''.join(x.itertext())
        else:
            for el in x:yield from body(el)
    for d in ET.fromstring(rawdata).iter():
        if d.get('class')!='xc dd':continue
        pars=list(body(d));refs=[x.get('id')for x in d.iter() if x.get('class')=='sf']
        name='O'+pars[0][0]
        add(name,name,pars,refs)
    assert len(names)==len(set(names))==11658+876
    alias={s:i for i,s in enumerate(names)}
    cross=[{alias[p]for p in ls if p in alias} for ls in xref]
    log('documents',len(names),'words',len(flat),'published cross-references',Counter(map(len,cross[11658:])))
    return names,fam,para,np.array(flat,dtype='<u4'),bounds,cross

def mask(n):return (1<<n)-1

def evidence(flat,bounds):
    # Compare all 48 bytes (12 word IDs) at every legal position. No hashing.
    lengths=np.diff(bounds)
    doc=np.repeat(np.arange(len(lengths),dtype=np.int32),lengths)
    a=np.lib.stride_tricks.sliding_window_view(flat,K)
    raw=a.view('V'+str(4*K)).ravel()
    order=np.argsort(raw,kind='stable').astype('i')
    order=order[doc[order]==doc[order+K-1]]
    keys=raw[order]
    eq=keys[1:]==keys[:-1]
    first=np.flatnonzero(eq & np.r_[True,~eq[:-1]])
    last=np.flatnonzero(eq & np.r_[~eq[1:],True])+2
    assert len(first)==len(last)
    log('repeated strings',len(first),'longest group',max(last-first))
    del keys,eq,raw,a
    # Keep document-level coverage for every pair (no frequency filter) and
    # start locations for phrases shared between 2 and 8 documents.
    hits=[defaultdict(list)for _ in lengths]
    common=[defaultdict(list)for _ in lengths]
    buckets=Counter()
    for start,stop in zip(first.tolist(),last.tolist()):
        p=order[start:stop]
        if doc[p[0]]==doc[p[-1]]:continue
        g=sorted(set(doc[p].tolist()))
        buckets[min(len(g),9)]+=1
        save_to=hits if len(g)<=8 else common
        for j in p.tolist():
            q=int(doc[j])
            for b in g:
                if b!=q:save_to[q][b].append(j)
    del order,doc
    coverage=[]
    for i,links in enumerate(hits):
        c={}
        for b in links.keys()|common[i].keys():
            if b in links:links[b].sort()
            starts=links.get(b,())
            if b in common[i]:starts=sorted(list(starts)+common[i][b])
            last=-K;z=0
            for t in starts:z+=min(K,t-last);last=t
            c[b]=z
        coverage.append(c);common[i].clear()
    log('repeated by document count, capped at 9',dict(sorted(buckets.items())))
    return hits,coverage

def partial(hits,i,a,b):
    # Only phrases fully contained in the query paragraph can be used.
    out={}
    for other,where in hits[i].items():
        j=bisect_left(where,a);stop=bisect_left(where,b-K+1)
        if j==stop:continue
        z=0
        for pos in where[j:stop]:z|=mask(K)<<(pos-a)
        out[other]=z
    return out

def best(d,n,names,families,strict):
    if not d:return None
    # A single rival can be smaller than 30. It cannot defeat a qualifying pair.
    highest=max(z.bit_count()for z in d.values())
    docs=[i for i,z in d.items() if z.bit_count()>=40]
    candidates=[]
    for l,r in permutations(docs,2):
        if strict and families[l]==families[r]:continue
        a,b=d[l],d[r]
        left=a&~b;right=b&~a
        nx=left.bit_count();ny=right.bit_count()
        if min(nx,ny)<40 or (a|b).bit_count()<highest+30:continue
        # Move the cut. Sites covered by both peers have identical support on either side.
        choices=[]
        for k in range(40,n-39):
            ll=left&mask(k);rr=right>>k
            x=ll.bit_count();y=rr.bit_count()
            if nx-x>10 or ny-y>10 or min(x,y)<40:continue
            gain=x+y+(a&b).bit_count()-highest
            if gain<30:continue
            u=ll.bit_length()
            v=k+(rr&-rr).bit_length()
            gap=v-u-1
            if gap>15:continue
            choices.append(((-min(x,y),-gain,gap),k,u,v,x,y))
        if choices:
            val=min(c[0]for c in choices)
            ties=[c for c in choices if c[0]==val]
            _,k,u,v,x,y=ties[0]
            candidates.append((val,names[l],names[r],x,y,[c[1]for c in ties],u,v))
    if not candidates:return None
    (neg,g,gap),a,b,x,y,ks,u,v=min(candidates)
    return dict(left=a,right=b,score=-neg,gain=-g,single=highest,exclusive_left=x,exclusive_right=y,
                left_anchor=u,right_anchor=v,gap=gap,first=ks[0],last=ks[-1],cuts=' '.join(map(str,ks)))

def tests():
    nm=['B','A','C'];fam=['g','g','other']
    z={0:mask(100),1:mask(69)<<105}
    q=best(z,174,nm,fam,False)
    assert (q['first'],q['last'],q['gain'],q['score'])==(100,105,69,69)
    assert best(z,174,nm,fam,True)is None
    assert best({**z,2:mask(174)},174,nm,fam,False)is None
    assert best({0:mask(100),1:mask(70)<<117},187,nm,fam,False)is None
    assert best({1:mask(75)<<99,0:mask(103)},174,nm,fam,False)['gap']==4

def main(collection,raw,brl,out):
    tests()
    names,fam,pp,w,bounds,xref=documents(collection,raw,brl)
    hits,coverage=evidence(w,bounds)
    bh=11658
    def length(i):return bounds[i+1]-bounds[i]
    def filtered(i,avoid=True):
        skip={i}|{j for j,z in coverage[i].items() if 5*z>=4*length(i)}
        if i>=bh:
            ids={fam[j] for j in xref[i]}
            skip|={j for j in hits[i]if fam[j] in ids}
        elif avoid:skip|={j for j in hits[i]if fam[j]==fam[i]}
        return skip
    entries=[];usable=Counter();counts=Counter()
    for i,pars in enumerate(pp):
        for kind in (('pooled','strict')if i<bh else ('published',)):
            strict=kind!='pooled'
            omit=filtered(i,strict)
            for ref,a,b in pars:
                if b-a<80:continue
                counts[kind]+=1
                d={j:z for j,z in partial(hits,i,a,b).items()if j not in omit}
                row=best(d,b-a,names,fam,strict)
                if row:entries.append(dict(group=kind,work=names[i],reference=ref,length=b-a,**row))
            if any(b-a>=80 for ref,a,b in pars):usable[kind]+=1
    entries.sort(key=lambda r:(r['group'],-r['score'],-r['gain'],r['gap'],r['work'],r['reference']))
    summary=[]
    for tag in ('pooled','strict','published'):
        r=[a for a in entries if a['group']==tag]
        summary.append(dict(group=tag,works=usable[tag],paragraphs=counts[tag],cases=len(r),
                  documents=len({a['work']for a in r}),pairs=len({(a['left'],a['right'])for a in r})))
    save(out/'shift-counts.csv',summary)
    if entries:save(out/'shift-cases.csv',entries)
    log('summaries',summary)
    # A known positive control has two different inventory families.
    eligible={}
    for i in range(bh,len(pp)):
        if len(xref[i])!=1:continue
        j=next(iter(xref[i]))
        if 4*coverage[i].get(j,0)<3*length(i):continue
        good=[r for r in pp[i]if r[2]-r[1]>=100]
        if good:eligible[i]=(j,good)
    rng=Random(271923)
    order=sorted(eligible,key=lambda j:names[j]);rng.shuffle(order)
    controls=[]
    def test(i,ref,a,b,second=None):
        n=b-a
        links={j:z for j,z in partial(hits,i,a,b).items()if j<bh}
        if second:
            alt,key,c,d=second
            n+=d-c
            for j,v in partial(hits,alt,c,d).items():
                if j<bh:links[j]=links.get(j,0)|(v<<(b-a))
            # Both complete halves are indexed. A match crossing the artificial join
            # must also be considered. Look it up among natural occurrences below.
            for offset in range(1,K):
                word=tuple(w[b-offset:b].tolist()+w[c:c+K-offset].tolist())
                for j in crossgrams.get(word,()):links[j]=links.get(j,0)|(mask(K)<<(b-a-offset))
            true=[fam[eligible[i][0]],fam[eligible[alt][0]]]
        else:
            alt=-1;key='';c=-1;true=['','']
            skip=filtered(i)
            links={j:v for j,v in links.items() if j not in skip}
        got=best(links,n,names,fam,True)
        left,right=('', '')if not got else (got['left'],got['right'])
        cuts=list(map(int,got['cuts'].split()))if got else []
        good=bool(second and got and [fam[lookup[left]],fam[lookup[right]]]==true)
        controls.append(dict(kind='joined'if second else 'whole',first_doc=names[i],reference=ref,
                   first_position=a+1-bounds[i],second_doc=names[alt]if second else '',
                   other_reference=key,second_position=c+1-bounds[alt]if second else '',
                   expect_left=true[0],expect_right=true[1],left=left,right=right,
                   score=got['score']if got else 0,cuts=' '.join(map(str,cuts)),
                   wide=int(bool(cuts)and cuts[-1]-cuts[0]>6),ordered=int(good),
                   exact=int(good and 100 in cuts),near=int(good and any(abs(u-100)<=3 for u in cuts))))
    lookup={p:i for i,p in enumerate(names)}
    pairs=[];crossgrams={}
    while len(order)>1 and len(pairs)<200:
        i=order.pop()
        k=next((k for k in range(len(order)-1,-1,-1)if fam[eligible[i][0]]!=fam[eligible[order[k]][0]]),None)
        if k is None:break
        alt=order.pop(k)
        ref,_,b=rng.choice(eligible[i][1])
        key,c,_=rng.choice(eligible[alt][1])
        pairs.append((i,ref,b-100,b,(alt,key,c,c+74)))
        for off in range(1,K):
            term=tuple(w[b-off:b].tolist()+w[c:c+K-off].tolist())
            crossgrams[term]=set()
    # For a new cross-seam gram the synthetic document counts as one.
    prefix={t[:2] for t in crossgrams}
    for i in range(len(names)):
        vals=w[bounds[i]:bounds[i+1]].tolist()
        for j in range(len(vals)-K+1):
            if (vals[j],vals[j+1]) in prefix:
                z=tuple(vals[j:j+K])
                if z in crossgrams:crossgrams[z].add(i)
    crossgrams={z:{j for j in js if j<bh}for z,js in crossgrams.items()if len(js)<=7}
    for args in pairs:test(*args)
    for i in range(bh,len(pp)):
        options=[p for p in pp[i]if p[2]-p[1]>=174]
        if options:
            ref,u,v=rng.choice(options);a=rng.randint(u,v-174)
            test(i,ref,a,a+174)
    save(out/'shift-controls.csv',controls)
    log('positive',len(pairs),'eligible',len(eligible),'controls',len(controls))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
