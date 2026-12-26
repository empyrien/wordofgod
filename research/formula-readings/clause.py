"""Search the other texts for the complete span and internal keys. No exports of running prose.
python3 -B clause.py RAW OUT
"""
from page_words import Path,sys,letters,write
from itertools import groupby
from bisect import bisect_right
from collections import Counter
from functools import cache

GAP='بذكري ثم استقمن على حبي كذلك يأمركن صاحب الأديان لا تجزعن'
BASE='BH09524'
norm=cache(letters)
fragment=[norm(w)for w in GAP.split()]
assert len(fragment)==11


def inspect(targets,ids,words,where):
    starts=[0]
    for w in words:starts.append(starts[-1]+len(w))
    body=''.join(words)
    table={a:i for i,a in enumerate(starts)}
    hits=[]
    def emit(key,a,b):
        i=bisect_right(starts,a)-1
        j=bisect_right(starts,b-1)-1
        return dict(kind=key,work=ids,p=where[i][0],w=where[i][1],endp=where[j][0],
                    endw=where[j][1],letters=b-a,words=j+1-i,bounds=int(a in table and b in table))
    for key,q in targets.items():
        a=body.find(q)
        while a>=0:
            hits.append(emit(key,a,a+len(q)))
            a=body.find(q,a+1)
    for i,z in enumerate(words):
        if z!=norm('افرحن'):continue
        for j in range(i+1,min(i+27,len(words)-1)):
            if words[j:j+2]==[norm('عن'),norm('المكاره')]:
                hits.append(emit('anchors',starts[i],starts[j+2]))
    return hits


def run(raw,out):
    keys={'full':fragment,'first5':fragment[:5],'last5':fragment[-5:],
          'left':['افرحن']+fragment[:3],'right':fragment[-2:]+['عن','المكاره']}
    for i in range(8):keys['four_%02d'%(i+1)]=fragment[i:i+4]
    for n,z in [(2,'two'),(3,'three')]:
        for j in range(len(fragment)-n+1):keys[z+'_%02d'%(j+1)]=fragment[j:j+n]
    terms={k:norm(''.join(w))for k,w in keys.items()}
    witness=['افرحن']+fragment+['عن','المكاره']
    fixture=inspect(terms,'fixture',witness,[(1,k+1)for k in range(len(witness))])
    assert {r['kind']for r in fixture}==set(terms)|{'anchors'}
    assert next(r['words']for r in fixture if r['kind']=='full')==11
    data=[];vol=Counter();tally=Counter();seen=set()
    for h,lines in groupby((l for l in (raw/'forms.tsv').open() if l.strip()),key=lambda l:l.split()[0]):
        assert h not in seen
        seen.add(h)
        vals=[];loc=[]
        for s in lines:
            _,p,*w=s.split()
            for j,t in enumerate(w,1):
                a=norm(t)
                if a:vals.append(a);loc.append((int(p),j))
        hits=inspect(terms,h,vals,loc)
        if h==BASE:
            assert any(r['kind']=='anchors' and r['words']==3 for r in hits)
            assert not any(r['kind']=='full'for r in hits)
            continue
        vol[h[:2]]+=1
        for z in hits:
            tally[z['kind'],h[:2]]+=1
            data.append(z)
    write(out/'page-clause.csv',data)
    summary=[dict(type=k,author=au,works=n,hits=tally[k,au],
                 matched_records=len({x['work']for x in data if x['kind']==k and x['work'][:2]==au}))
             for k in list(terms)+['anchors']for au,n in sorted(vol.items())]
    write(out/'page-clause-counts.csv',summary)
    print(vol,tally)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
