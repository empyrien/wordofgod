"""Map named pairs from identification-blind panels. No text exported.
python3 -B dispatch_pairs.py RAW PREP PAGE_SEEK OUT
"""
from dispatch import read,write,Counter,letters,sources,Path,sys,re,accumulate
from postal import seek
from itertools import groupby
from collections import defaultdict
from bisect import bisect_right,bisect_left


def panel(data):
    def lines(n):return {r['code']:r for r in read(data/f'dispatch-{n}.csv')}
    a=lines('a');b=lines('b');s=lines('sites')
    assert len(a)==251 and a.keys()==b.keys()==s.keys()
    for k,r in b.items():
        same=a[k]['class']=='LIST'
        if r['class']!='LIST':
            assert not same
            continue
        n=tuple(letters(v.strip())for v in(a[k]if same else r)['names'].split('/'))
        assert len(n)==2 and min(map(len,n)) and r['n']=='2'
        yield k,dict(site=s[k],same=int(same),names=n)


def passages(raw,prep,cases):
    need=defaultdict(list)
    for k,r in cases.items():need[r['site']['source']].append(k)
    books={}
    q={}
    for h,parts in sources(raw,prep):
        if h.isdigit():books[h]=parts
        if h not in need:continue
        z=''.join(w for p,j,w in parts)
        for k in need[h]:
            r=cases[k]['site']
            offset=int(r['offset'])
            assert offset==sum(len(w)for _,_,w in parts[:int(r['word'])-1])
            q[k]=z[max(0,offset-180):offset+90]
    assert cases.keys()==q.keys()
    return books,q


def spans(prog,books,q,cases):
    for h,parts in books.items():
        z=''.join(w for p,i,w in parts)
        idx=list(accumulate(len(w)for p,i,w in parts))
        matches=seek(prog,[z],q.values())
        for (k,s),hits in zip(q.items(),matches,strict=True):
            selfmatch=0
            for lo,hi,d,a,b in hits:
                if d*5>len(s):continue
                own=cases[k]['site']['source']==h and a<=int(cases[k]['site']['offset'])<b
                selfmatch+=own
                p,t,_=parts[bisect_right(idx,a)]
                u,r,_=parts[bisect_right(idx,b-1)]
                yield dict(code=k,both=cases[k]['same'],volume=h,own=int(own),n=len(s),
                           edit=d,begin=a,end=b,first=p,last=u,para=t,end_para=r)
            if cases[k]['site']['source']==h:assert selfmatch


def loci(books,terms):
    for h,parts in books.items():
        z=''.join(w for p,i,w in parts)
        idx=list(accumulate(len(w)for p,i,w in parts))
        starts={0,*idx};base={}
        ends={}
        for (p,j,w),b in zip(parts,idx):
            base.setdefault(j,b-len(w));ends[j]=b
        for key in sorted(terms):
            i=-1
            while (i:=z.find(key,i+1))>=0:
                p,j,_=parts[bisect_right(idx,i)]
                b=i+len(key);d=i-base[j];call=z[max(i-2,0):i]=='يا'
                br=ends[j]
                line=z[base[j]:br];nxt=z[br:br+30]
                h0=nxt.startswith(('يا','بسم','هو','الهي','الله','ان','الايا'))
                hint=any(x in z[b:min(len(z),b+65)] for x in ('بسم','هوال','يا'))
                yield key,dict(term=terms[key],volume=h,page=p,para=j,begin=i,end=b,
                     edge=int(i in starts and b in starts),within=d,length=len(line),call=int(call),
                     lead=int(d<=36 or call),next=int(h0),hint=int(hint))


def closest(a,b):
    # Smallest forward distance, with ties broken by earlier pair.
    j=0;best=None
    for x in a:
        while j<len(b)and b[j]['begin']<x['end']:j+=1
        if j>=len(b):break
        y=b[j];d=y['begin']-x['end']
        if best is None or d<best[0]:best=d,x['begin'],y['begin']
    return tuple(best or ('','',''))


def near(item,windows):
    return min((max(item['begin']-x['end'],x['begin']-item['end'],0)
                for x in windows),default=10**9)


def summaries(books,cases,anchors,allhits,terms):
    hits=defaultdict(list);where=defaultdict(list)
    for x in allhits:hits[x['volume'],x['term']].append(x)
    for x in anchors:where[x['volume'],x['code']].append(x)
    for k,r in cases.items():
        u,v=[terms[t]for t in r['names']]
        for h in books:
            win=where[h,k]
            xy=[hits[h,n]for n in (u,v)]
            if not win and not all(xy):continue
            take=[[x for x in row if near(x,win)>=2000]for row in xy]
            ab=[[x for x in row if x['lead']]for row in take]
            row=dict(code=k,both=r['same'],source=r['site']['source'],volume=h,
                     places=len(win),a=u,b=v,all_a=len(xy[0]),all_b=len(xy[1]),
                     far_a=len(take[0]),far_b=len(take[1]),
                     border=sum(1650<=near(x,win)<2000 for li in xy for x in li),
                     lead_a=len(ab[0]),lead_b=len(ab[1]))
            for keys,li in [('any',take),('lead',ab)]:
                for vs,name in [(li,'ab'),(li[::-1],'ba')]:
                    n1,n2,n3=closest(*vs)
                    row[f'{keys}_{name}']=n1;row[f'{keys}_{name}_x']=n2;row[f'{keys}_{name}_y']=n3
            yield row


def calls(raw,out):
    ds=read(out/'dispatch-sites.csv')
    a=next(r for r in ds if r['code']=='T190')
    words=[]
    for l in (raw/'forms.tsv').open():
        if l[:7]!=a['source']:continue
        h,k,*w=l.split()
        words.extend((k,t)for s in w if(t:=letters(s)))
    i=int(a['word'])-1+int(a['width'])+35
    assert words[i-1][1]=='تجد'
    s=''.join(x for _,x in words[i:i+500]);assert len(words[i:i+500])==500
    print('T190',words[i][0],words[i+499][0],s.count('ياباقر'),s.count('باقر'))


def run(raw,prep,prog,out):
    assert closest([dict(begin=4,end=8)],[dict(begin=4,end=12),dict(begin=15,end=16)])==(7,4,15)
    cases=dict(panel(out))
    books,q=passages(raw,prep,cases)
    terms={}
    for k,r in cases.items():
        for j,name in enumerate(r['names']):terms.setdefault(name,k+'ab'[j])
    print(len(terms),len(books),len(cases),flush=True)
    a=list(spans(prog,books,q,cases));write(out/'dispatch-map.csv',a)
    z=[x for name,x in loci(books,terms)];write(out/'dispatch-names.csv',z)
    y=list(summaries(books,cases,a,z,terms));write(out/'dispatch-pairs.csv',y)
    for r in y:
        if r['places']and r['both']:print(*list(r.values())[:14],r['any_ab'],r['any_ba'])
    print(len(a),len(z),len(y))
    calls(raw,out)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
