"""Audit spelling latitude on all four-token verses. Only coordinates and counts leave the corpus.
python3 -B research/formula-readings/moon.py QURAN_JSON OUT
"""
import sys,csv,json,hashlib
from pathlib import Path
from itertools import product
from collections import defaultdict
SHA='d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4'
# Use the spelling order explicitly. Ṣād belongs between fāʾ and qāf.
LET='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
VAL={x:(i%9+1)*10**(i//9)for i,x in enumerate(LET)}
VAL.update({'ى':10,'ئ':10,'ؤ':6,'ء':1,'أ':1,'إ':1,'آ':1})
YEARS=(1260,1269,1270,1280)
MARKS='ةٱ'
WAYS=('written','initial','drop')
SPELL=tuple(product(WAYS,(5,400)))
def plain(tok):
    return ''.join(x for x in tok if x in VAL or x in MARKS)
def value(s,wasl='written',ta=5):
    return sum(ta if x=='ة'else int(wasl=='written'or (wasl=='initial'and j==0)) if x=='ٱ'else VAL[x]
               for j,x in enumerate(s))
def verses(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
    blocks=json.loads(path.read_text())
    assert len(blocks)==114 and sum(len(s['verses'])for s in blocks)==6236
    found={}
    for i,b in enumerate(blocks,1):
        assert i==b['id']
        for j,v in enumerate(b['verses'],1):
            assert j==v['id']
            t=v['text'].split()
            if len(t)!=4:continue
            extra={x for x in ''.join(t) if x not in VAL and x not in MARKS}
            assert all(x=='ـ'or ord(x)>=0x64b for x in extra)
            found[f'{i}.{j}']=tuple(plain(x) for x in t)
    assert len(found)==531
    return found

def span_counts(words,strip=False):
    for i in range(4):
        for j in range(i+1,5):
            t=''.join(words[i:j]);strip_ok=i>0 and words[i].startswith('و') and len(words[i])>1
            if not t:continue
            for d in range(1+int(bool(strip and strip_ok))):
                yield i+1,j,d,[value(t[d:],*arm)for arm in SPELL]

def save(out,name,fields,ls):
    with (out/f'moon-{name}.csv').open('w',newline='')as f:
        g=csv.writer(f,lineterminator='\n');g.writerow(fields.split());g.writerows(ls)
def run(path,out):
    assert len(LET)==28 and VAL['ص']==90 and VAL['ت']==400 and VAL['غ']==1000
    source=verses(path);target=source['54.1']
    assert target==('ٱقتربت','ٱلساعة','وٱنشق','ٱلقمر')
    assert [value(t)for t in target]==[1103,167,457,371]
    assert [value(''.join(target[:2]),*arm)for arm in SPELL]==[1270,1665,1269,1664,1268,1663]
    assert value(''.join(target))==2098
    out.mkdir(exist_ok=True,parents=True)
    panel=[];hits=[];dist=defaultdict(list);single=[];dep=[]
    for key,t in source.items():
        entries=list(span_counts(t,True))
        for start,end,w,values in entries:
            if key=='54.1':panel.append([start,end,w,*values])
            for (mode,ta),x in zip(SPELL,values):
                if x in YEARS:hits.append([key,start,end,w,mode,ta,x])
            if not w and values[0]==1270 and values[2]==1269:
                dep.append((key,start,end))
        pairs=[t[k]+t[k+1]for k in range(3)if t[k+1].startswith('ٱل') and (t[k]+t[k+1])[1:].count('ٱ')==1]
        for p in pairs:assert value(p)-value(p,'initial')==1
        single.append([key,int(all(t)),len(pairs),sum(value(p)-value(p,'initial')==1 for p in pairs),
                       value(''.join(t)),value(''.join(t[:2])),value(''.join(t[:2]),'initial')])
        if key=='54.1':continue
        for span,(p,q)in [('whole',(1,4)),('opening',(1,2)),('any',(0,0))]:
            for what,ii in [('written',[0]),('initial',[2]),('all',range(len(SPELL)))]:
                for strip in [0,1]:
                    if strip and span!='any':continue
                    allv={z[k]for i,j,w,z in entries if w<=strip and (not p or (i,j)==(p,q))for k in ii}
                    diff=min(abs(y-x) for y in YEARS for x in allv)
                    dist[span,what,strip].append((key,t,diff,allv))
    heads='scope spelling allow_detach n unique_forms values_tested exact exact_forms off1 off2_5 off6_10 off11_19 off20_plus y1260 y1269 y1270 y1280'
    totals=[]
    for spec,arr in dist.items():
        assert len(arr)==530
        g=lambda z:sum(z(a[2]) for a in arr)
        totals.append([*spec,len(arr),len({x[1]for x in arr}),sum(len(x[3])for x in arr),g(lambda q:q==0),
            len({x[1]for x in arr if not x[2]}),g(lambda q:q==1),g(lambda q:2<=q<=5),g(lambda q:6<=q<=10),
            g(lambda q:11<=q<=19),g(lambda q:q>=20),*[sum(t in x[3]for x in arr)for t in YEARS]])
        assert sum(totals[-1][i]for i in (6,8,9,10,11,12))==530
    save(out,'target','first last detached written5 written400 initial5 initial400 drop5 drop400',panel)
    save(out,'places','verse first last detached wasl ta year',hits)
    save(out,'counts',heads,totals)
    save(out,'opening','verse four_nonempty pairs delta_one total written_first_two initial_first_two',single)
    save(out,'dependent','verse first last',dep)
    print('pairs',sum(z[2]for z in single),'distinct passages',len(set(source.values())),'empty tokens',sum(1-z[1]for z in single))
    print('dependent pairs',dep)
    print('matches',len(hits),'unique verses',len({h[0]for h in hits}))
if __name__=='__main__':run(*map(Path,sys.argv[1:]))
