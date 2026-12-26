"""Locate predicted whole Tablets, including the poorest matches, in typed companions.
python3 -B page_words.py RAW PREP PAGE_SEEK OUT
"""
import csv,sys,random,subprocess
from pathlib import Path
from collections import defaultdict
from bisect import bisect_right
from statistics import mean
from itertools import accumulate
import numpy as np
from measure import write
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'epistle-context'))
from typed import paras,letters,align


def read(file,sep=','):
    with file.open(encoding='utf-8-sig')as f:return list(csv.DictReader(f,delimiter=sep))


# pin, source interval, interval in the other book, expected presence in the other
CASES=[
('BH01447',19,29,32,32,27,31,1),
('BH09524',19,57,58,32,53,55,1),
('BH09338',19,185,186,32,166,169,1),
('BH09863',19,193,194,32,175,177,1),
('BH01410',71,330,332,36,157,159,0),
('BH08903',71,332,333,36,157,159,0),
('BH04009',71,220,221,36,60,62,0),
('BH02388',26,187,189,15,177,179,1)]
SEEK={k for k,*_ in CASES}|{'BH01726','BH01824','BH00748','BH05778','BH03851','BH10227'}


def load(raw,names=SEEK):
    words=defaultdict(list)
    for l in (raw/'forms.tsv').open():
        if l[:7] in names:
            h,p,*x=l.split()
            words[h].extend(x)
    assert set(words)==names
    return {k:letters(''.join(z))for k,z in sorted(words.items())}


def docs(prep,needed=None):
    loc=defaultdict(dict)
    for r in read(prep/'coordinates.tsv','\t'):
        loc[int(r['witness'])][int(r['paragraph'])]=int(r['page'])
    for r in read(prep/'witness-manifest.tsv','\t'):
        v=int(r['witness'])
        if needed is not None and v not in needed:continue
        items=paras(Path(r['docx']))
        yield v,[(p,i,letters(items[i]))for i,p in loc[v].items() if letters(items[i])]


def get(prog,text,queries):
    chars=sorted(set(text+''.join(queries)))
    assert len(chars)<=93 and len(text)>0
    tr=str.maketrans(''.join(chars),''.join(chr(i+33)for i in range(len(chars))))
    inp=' '.join([text.translate(tr),str(len(queries)),*(q.translate(tr)for q in queries)])
    ans=subprocess.run([str(prog.resolve())],input=inp,text=True,capture_output=True,check=True)
    output=[tuple(map(int,s.split()))for s in ans.stdout.splitlines()]
    assert len(output)==len(queries)
    return output


def checks(prog):
    rng=random.Random(18312)
    for w in [4,63,64,65,127,128,129,250]:
        choose=lambda n:''.join(rng.choices('abcde',k=n))
        text=choose(291)
        qs=[choose(w),text[3:3+w],choose(w//2)+text[17:17+w//2],text[-w:]]
        for q,(cost,a,b)in zip(qs,get(prog,text,qs)):
            official=align(q,text)
            assert cost==official[2] and b==official[1],(w,cost,b,official[:3])
            assert align(q,text[a:b])[2]==cost


def locate(prog,doc,queries):
    ends=list(accumulate(len(x[2])for x in doc))
    joined=''.join(x[2]for x in doc)
    ans=get(prog,joined,list(queries.values()))
    for (h,q),(d,a,b)in zip(queries.items(),ans,strict=True):
        if b>a:
            u=doc[bisect_right(ends,a)];v=doc[bisect_right(ends,b-1)]
        else:u=v=('','')
        yield dict(pin=h,n=len(q),edit=d,ratio=round(1-d/len(q),6),pass80=int(d*5<=len(q)),
                   first=u[0],last=v[0],para=u[1],end_para=v[1],begin=a,end=b)


def ranks(x):
    a=np.array(x)
    return (a[:,None]>a).sum(1)+(a[:,None]==a).sum(1)/2


def taper(raw,out):
    md={r['PIN']:int(r['Word count'])for r in read(raw/'catalog.csv')if r['Word count'].isdigit()}
    data=[r for r in read(out/'page-detail.csv')if r['width']=='3' and r['rank']=='2']
    rows=[];lengths=[]
    for b,c in [('a','left'),('b','right')]:
        w=[(i,md.get(r[c]))for i,r in enumerate(data,1)]
        known=[(i,v)for i,v in w if v is not None]
        a,x=zip(*known)
        k=len(data)//5
        rows.append(dict(volume=data[0][b],n=len(data),known=len(x),
                    rho=round(float(np.corrcoef(ranks(a),ranks(x))[0,1]),6),
                    positions_per_end=k,first=round(mean(v for i,v in known if i<=k),2),
                    last=round(mean(v for i,v in known if i>len(w)-k),2)))
        lengths.extend(dict(volume=data[0][b],rank=i,pin=data[i-1][c],words=v or '')for i,v in w)
    write(out/'page-taper.csv',rows)
    write(out/'page-counts.csv',lengths)


def run(raw,prep,prog,out):
    checks(prog)
    taper(raw,out)
    query=load(raw)
    cases=defaultdict(list)
    for i,(h,v,p,q,u,r,s,expected)in enumerate(CASES,1):
        cases[v].append((i,h,p,q,'source',1))
        cases[u].append((i,h,r,s,'test',expected))
    rows=[];all_vol=[]
    for v,doc in docs(prep):
        for i,h,x,y,role,expected in cases[v]:
            sub=[r for r in doc if x<=r[0]<=y]
            z,=locate(prog,sub,{h:query[h]})
            rows.append(dict(case=i,role=role,volume=v,lo=x,hi=y,expected=expected,**z))
            print(v,role,h,z['ratio'],z['first'],z['last'],flush=True)
        for a in locate(prog,doc,query):
            all_vol.append(dict(volume=v,**a))
    assert len(rows)==16 and len(all_vol)==53*len(query)
    write(out/'page-targets.csv',sorted(rows,key=lambda r:(r['case'],r['role'])))
    write(out/'page-whole.csv',all_vol)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
