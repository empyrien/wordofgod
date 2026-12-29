"""Locate the four memoir anchors, without requiring a particular order.
python3 -B jud_memory.py RAW BRL_XHTML OUT
"""
from pathlib import Path
from collections import Counter
import sys,re
from hashlib import sha256
from xml.etree import ElementTree as ET
from unnamed import documents,letters,locate
from physician import save
PHRASES=['شهادت میدهد بر شهادت','الشهید یمشی و یتکلم','در مدینه عشاق ظاهر','جوهری از جواهر ثمینه']
IDS='571744404 424755542 778805061 927261227 326839805 772562112'.split()

def find(ps):
    t,pos=locate(ps)
    y=[]
    for i,s in enumerate(PHRASES,1):
        g=letters(s)
        for m in re.finditer('(?='+g+')',t):
            a=m.start();b=a+len(g)
            y.append((a,str(i),pos(a),pos(b-1),sha256(t[max(0,a-28):b+28].encode()).hexdigest()))
    return sorted(y)
def official(file):
    data={}
    for p in ET.parse(file).iter():
        if not p.tag.endswith('}p'):continue
        for s in p.iter():
            if s.get('id')in IDS:
                assert s.get('id') not in data
                data[s.get('id')]=letters(''.join(p.itertext()))
    assert list(data)==IDS
    yield 'published BH00743',list(data.items())
def main(raw,brl,out):
    rows=[];by=[];counts=Counter()
    for src,items in [('PI',documents(raw)),('BRL',official(brl))]:
        for p,ps in items:
            if not any(x for i,x in ps):continue
            for k in ('all',p[:2]):
                counts[src,k,'works']+=1
            h=find(ps)
            if not h:continue
            s=''.join(i for a,i,l,r,g in h)
            for a,i,l,r,g in h:
                rows.append(dict(source=src,work=p,phrase=i,start=l,end=r,sha256=g))
            by.append(dict(source=src,work=p,order=s,distinct=len(set(s))))
            for labels in ('1','2','3','4','12','34','123','234','1234'):
                if set(labels).issubset(s):
                    for k in ('all',p[:2]):counts[src,k,labels]+=1
    save(out/'memory-sites.csv',rows)
    save(out/'memory-works.csv',by)
    total=[]
    for src,keys in [('PI',('BB','BH','AB','all')),('BRL',('all',))]:
        for tag in keys:
            total.append(dict(source=src,panel=tag,**{labels:counts[src,tag,labels]for labels in
                       ('works','1','2','3','4','12','34','123','234','1234')}))
    save(out/'memory-counts.csv',total)
    print(total[-2],total[-1])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
