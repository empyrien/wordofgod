"""Audit every unexpected location. Run after speech_read.py.
python3 -B speech_audit.py RAW PREP PAGE_SEEK OUT
"""
from speech import bank,read,letters,Path,sys,write,docs,locate,defaultdict
from speech_read import answers
from page_words import align,subprocess,accumulate,bisect_right
from collections import Counter

OTHER={23:['BH00107','BH04450','BH04091'],28:['BH00276','BH01024','BH09985','BH00242'],
       42:['BH00382','BH01063','BH00554','BH00100']}


def audit_inventory(prog,all_docs,queries):
    """Use a quick test for each work and query, followed by a full list
    of possible ends in records which have at least one match."""
    items=[(h,''.join(w.values()))for h,w in sorted(all_docs.items()) if any(w.values())]
    symbols=sorted(set(''.join(t for _,t in items)+''.join(queries.values())))
    assert len(symbols)<=93
    tr=str.maketrans(''.join(symbols),''.join(chr(k+33)for k in range(len(symbols))))
    tail=' '.join([str(len(queries)),*(q.translate(tr)for q in queries.values())])
    rows=[];nearest={}
    for k in range(0,len(items),400):
        group=items[k:k+400]
        txt='\n'.join(b.translate(tr)+' '+tail for h,b in group)
        ret=subprocess.run([str(prog.resolve())],input=txt,capture_output=True,text=True,check=True)
        found=iter(tuple(map(int,s.split()))for s in ret.stdout.splitlines())
        for h,t in group:
            for name,q in queries.items():
                d,i,j=next(found)
                z=(d,h,i,j)
                if d*5>len(q):
                    nearest[name]=min(z,nearest.get(name,z))
                    continue
                # Full final row of the semi-global unit-cost edit program.
                row=[0]*(len(t)+1)
                for a,x in enumerate(q,1):
                    prev=row;row=[a]
                    for b,y in enumerate(t,1):
                        row.append(min(prev[b-1]+(x!=y),prev[b]+1,row[-1]+1))
                assert (min(row),row.index(d))==(d,j)
                # Adjacent passing endpoints are one range. Retain its best.
                good=[k for k,e in enumerate(row)if e*5<=len(q)]
                p=list(all_docs[h]);ends=list(accumulate(map(len,all_docs[h].values())))
                while good:
                    lo=hi=good.pop(0)
                    while good and good[0]==hi+1:hi=good.pop(0)
                    e,j=min((row[k],k)for k in range(lo,hi+1))
                    base=max(0,j-len(q)-e)
                    a,b,c,_=align(q,t[base:j])
                    assert c==e
                    if b+base!=j: # Require an alignment ending at this particular endpoint.
                        a=j-base-align(q[::-1],t[base:j][::-1])[1]
                    i=base+a
                    rows.append(dict(id=name,work=h,n=len(q),lo=lo,hi=hi,edit=e,
                              first=p[bisect_right(ends,i)],last=p[bisect_right(ends,j-1)],start=i,end=j))
        assert next(found,None)is None
    print('inventory',len(items),'passing ranges',len(rows),'next costs',nearest)
    return rows


def run(raw,prep,prog,out):
    data=[r for r in read(out/'speech-readings.csv')if r['shift']=='0']
    extra=[r for r in data if r['listed']=='0']
    assert sorted((int(r['volume']),r['work'])for r in extra)==[(v,q[0])for v,q in OTHER.items()]
    missed=[r for r in data if r['success']=='0']
    leads=bank(raw)[1];solution=answers(raw,set(leads))
    works=defaultdict(dict)
    for s in (raw/'forms.tsv').open():
        if not s.strip():continue
        h,p,*w=s.split()
        assert int(p)not in works[h]
        works[h][int(p)]=letters(''.join(w))
    strings={r['id']:leads[r['id']]+''.join(solution[r['id']][:2])for r in extra}
    results=audit_inventory(prog,works,strings)
    write(out/'speech-others.csv',results)
    ranges=[];repairs=[]
    for v,doc in docs(prep,set(OTHER)|{int(r['volume'])for r in missed}):
        body=''.join(z for _,_,z in doc)
        if v in OTHER:
            queries={h:''.join(works[h].values())for h in OTHER[v]}
            for h in OTHER[v]:
                queries.update({f'{h}-{p}':s for p,s in works[h].items() if s})
            for a in locate(prog,doc,queries):
                if '-' not in a['pin']:print('whole',v,a['pin'],a['ratio'],a['first'],a['last'])
                ranges.append(dict(volume=v,**a))
        for r in extra+missed:
            if v!=int(r['volume']):continue
            name=r['id'];cut=int(r['start'])
            l,t,_=solution[name]
            for part,q,b in [('intro',leads[name],cut-74),('first',l,cut),('next',t,int(r['split'])),
                            ('whole',l+t,cut),('full',leads[name]+l+t,cut-74)]:
                base=max(0,b-400)
                a,j,d,_=align(q,body[base:b+len(q)+400])
                repairs.append(dict(id=name,volume=v,part=part,expected=b,actual=base+a,end=base+j,
                               move=base+a-b,n=len(q),edit=d,ratio=round(1-d/len(q),6)))
    write(out/'speech-extent.csv',ranges)
    write(out/'speech-nearby.csv',repairs)
    print('volume pairs',Counter((r['source'],r['dest'])for r in read(out/'speech-lock.csv')if r['dest']))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
