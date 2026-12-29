"""Source locations, spelling and blind control checks for Claude Code's sequence reader."""
from pathlib import Path
from bisect import bisect_right,bisect_left
from hashlib import sha256
from xml.etree import ElementTree as ET
import csv,gzip,sys,math
import numpy as np
from sarraj import prepare,alphabet,records,tokens
from marks import windows
from scope import assemble,save

def rows(f):
    with f.open()as h:return list(csv.DictReader(h))

def compare(raw,brl,home):
    _,forms=alphabet(raw)
    _,_,_,ends,ix=next(r for r in records(raw,('BH',))if r[0]=='BH00127')
    a=[forms[i]for i in ix]
    assert sha256(brl.read_bytes()).hexdigest()=='238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7'
    ds=[x for x in ET.fromstring(brl.read_bytes()).iter()if x.get('class')=='xc dd']
    dr=next(doc for doc in ds if '663346011'in {q.get('id')for q in doc.iter()})
    parts=[(p.find('.//{*}a').get('id'),tokens(''.join(p.itertext())))
           for p in dr[0].iter()if p.tag.endswith('}p')]
    b=sum((t for _,t in parts),[])
    bp=[j for j,q in parts for u in q]
    def pairs(w):
        assert prepare.val(w[-1])!=71
        return [(i,x,w[i+1])for i,x in enumerate(w[:-1])if prepare.val(x)==71]
    pi=pairs(a);off=pairs(b)
    assert (len(a),len(b),len(pi),len(off))==(3800,3798,61,61)
    table=[]
    for i,((j,x,y),(k,u,v))in enumerate(zip(pi,off,strict=True),1):
        assert (x,y)==(u,v)and bp[k]==bp[k+1] and j+1 not in ends
        table.append(dict(rank=i,selected=int(33<=i<=56),pi=j+1,paragraph=bisect_right(ends,j)+1,
                       brl=k+1,ref=bp[k],marker=x,follower=y))
    v,f=alphabet(raw);meta,w,edges=assemble(raw)
    end=np.zeros(len(w),bool);end[edges-1]=True
    strict=windows(v,w,meta,end)
    other=windows(np.array(v,dtype='i')-np.array([s.count(chr(0x674))for s in f]),w,meta,end)
    results=[]
    for r in rows(home/'selected.csv')[:5]:
        p,n,s=r['work'],int(r['number']),int(r['start'])
        pos,=[z for (h,z),m in strict.items() if h==p and n==m and z[0]==s]
        if p=='BH00127':assert pos==tuple(q['pi']for q in table if q['selected'])
        alt=next((z for (h,z),m in other.items() if h==p and n==m and z[0]==s),())
        same=next((j for j,(a,b) in enumerate(zip(pos,alt))if a!=b),len(alt))
        results.append(dict(work=p,number=n,identical_prefix=same,positions=' '.join(map(str,pos)),
                            alternate=' '.join(map(str,alt))))
    save(home/'qahir.csv',table);save(home/'spelling.csv',results)
    print('same prefix at the same value', [q['identical_prefix'] for q in results])

def check(home):
    def load(t):return rows(home/(t+'.csv'))
    cards=load('cards')
    assert len(cards)==30
    for n in ['16','24']:
        tags={r['id']:r for r in load('votes-'+n)}
        assert len(tags)==30 and set(tags)=={r['t'+n]for r in cards}
        for r in cards:
            v=tags[r['t'+n]]
            if r['condition']=='intact':assert v['Claude_Code']==v['Codex']=='Y'
            elif r['condition']=='selected':assert v['Claude_Code']==v['Codex']=='N'
        prev=rows(home.parent/'cards.csv')
        overlap=[(a,b) for a in prev for b in cards if a['sha'+n]==b['sha'+n]]
        assert len(overlap)==1 and overlap[0][0]['condition']==overlap[0][1]['condition']=='letters'
    maxima={}
    for model in ['sequence','primary','second']:
        paths=home.parent/model
        for row in rows(paths/'test.csv'):
            fam=row['family']
            y=[r for r in rows(paths/'maxima.csv')if r['family']==fam]
            assert [int(r['map'])for r in y]==list(range(2000))
            x=[max(int(r['ar']),int(r['fa']))/(1e6*math.sqrt(int(r['qualified']))) for r in y]
            assert sum(z>=x[0]-1e-12 for z in x)==int(row['rank'])
            maxima[model,fam]=(x,sorted(x))
    with gzip.open(home/'supplied.csv.gz','rt')as h:sample=list(csv.DictReader(h))
    assert len(sample)==18000
    status={};refs={}
    for r in sample:
        group=(r['language'],r['reference'],r['condition'],int(r['trial']))
        identity=tuple(r[k]for k in ['work','window','mask','text_sha256'])
        assert refs.setdefault(group,identity)==identity
        mx,sorted_scores=maxima[r['model'],r['reference']]
        i=int(r['trial'])
        val=max(int(r['ar']),int(r['fa']))/(1e6*math.sqrt(int(r['mask']).bit_count()))
        assert abs(val-float(r['score']))<1e-9
        rank=1+2000-bisect_left(sorted_scores,val-1e-12)-int(mx[i]>=val-1e-12)
        win=int(val>mx[i]+1e-12);pas=int(val>0 and win and rank<=20)
        assert (win,pas,rank)==tuple(int(r[k])for k in ['won','passed','rank'])
        status[r['model'],group]=(win,pas)
    assert len(status)==18000 and len(refs)==6000
    for r in load('recovery'):
        ids=range(1,101)if r['split']=='same'else range(101,501)
        idx=[(r['language'],r['reference'],r['condition'],i)for i in ids]
        results=[status[r['model'],key]for key in idx]
        base=[status['primary',key][1]for key in idx]
        assert sum(z[0]for z in results)==int(r['won'])
        assert sum(z[1]for z in results)==int(r['passed'])
        assert sum(z[1]>b for z,b in zip(results,base))==int(r['gained'])
        assert sum(z[1]<b for z,b in zip(results,base))==int(r['lost'])
    print('18,000 matched scores, 12,000 maxima and 120 reader decisions checked.')

if __name__=='__main__':
    if len(sys.argv)==1:check(Path(__file__).resolve().parent/'data'/'sequence')
    else:compare(*map(Path,sys.argv[1:]))
