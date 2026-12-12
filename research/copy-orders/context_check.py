"""Locate the extra wording fixed in contexts.md."""
import json
from bisect import bisect_right
from roots import HERE, save, load, normalize, FOLD
from orders import cli

BOOK='BB00003'
queries=[
 (3,15,'انت خير الغافرين'),
 (5,16,'ما اصاب من مصيبة'),
 (6,7,'عزيز عليه ما عنتم'),
 (7,15,'له الاسماء الحسني'),
 (8,4,'انا ارسلناك'),
 (9,17,'من الماء كل شيء حي'),
 (10,4,'فاغرقناهم اجمعين'),
 (11,13,'الشمس عليه دليلا'),
 (13,10,'انكم عائدون'),
 (16,11,'بخير منها او مثلها')
]


# Extra spelling controls added after the first scoring. Never contribute to exact.
other={3:['انت خير الغفرين'],8:['انا ارسلنك'],9:['من الماء كل شيىء حي'],
       10:['فاغرقنهم اجمعين']}


def run(folder):
    rows=json.loads((HERE.parent/'last-gate/key.json').read_text())['comparison']['rows']
    marks={p:(u,g) for p,u,g,*_ in rows}
    assert len(marks)==176
    runs=[]
    for u,g,q in queries:
        sought=[[u,g+i] for i in range(3 if u==8 else 2)]
        runs.append(dict(words=q,target=sought,available=[[p,*d]for p,d in marks.items()
                         if list(d)in sought],exact=[],compact=[],alternate=[]))
    for pin,pars in load(folder):
        if pin.startswith('AB'):continue
        idx=list(marks) if pin==BOOK else [1]
        if idx[0]!=1:idx.insert(0,1)
        for left,right in zip(idx,idx[1:]+[len(pars)+1]):
            gate=marks.get(left) if pin==BOOK else None
            text=[normalize(p).translate(FOLD) for p in pars[left-1:right-1]]
            for kind,sep in [('exact',' '),('compact','')]:
                start=[]
                length=0
                pieces=[]
                for p in text:
                    chunk=p.replace(' ',sep)
                    if chunk:pieces.append(chunk)
                    start.append(length)
                    if chunk:length+=len(chunk)+len(sep)
                full=sep+sep.join(pieces)+sep
                for a in runs:
                    query=normalize(a['words']).translate(FOLD).replace(' ',sep)
                    variants=[query]
                    if kind=='exact' and a is runs[0]:variants+=['و'+query]
                    for v in variants:
                        i=full.find(sep+v+sep)
                        while i!=-1:
                            h=bisect_right(start,i)-1
                            a[kind].append([pin,left+h,i-start[h]+1,gate])
                            i=full.find(sep+v+sep,i+1)
                    if kind=='compact':
                        for probe in other.get(a['target'][0][0],[]):
                            q=normalize(probe).translate(FOLD).replace(' ','')
                            i=full.find(q)
                            while i!=-1:
                                h=bisect_right(start,i)-1
                                a['alternate'].append([pin,left+h,i-start[h]+1,gate])
                                i=full.find(q,i+1)
    return runs


if __name__=='__main__':
    a=cli()
    data=run(a.collection)
    for x in data:
        print(x['target'],x['available'])
        for kind in ['exact','compact','alternate']:
            r=x[kind]
            print(kind,[i for i in r if i[0]==BOOK],sum(i[0][:2]=='BB'and i[0]!=BOOK for i in r),
                  sum(i[0][:2]=='BH' for i in r))
    save('contexts.json',data,a.write)
