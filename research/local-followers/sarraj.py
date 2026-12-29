"""Audit the leading value in four digital witnesses.
python3 -B sarraj.py RAW OFFICIAL_DOCX TYPED_35_DOCX TYPED_73_DOCX OUT
"""
import sys,csv,re
from pathlib import Path
from hashlib import sha256
from bisect import bisect_right
from scope import alphabet,save
from stream import records
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/k)for k in ('epistle-context','number-readings')]
from typed import paras
import prepare
REF='c6cbdce0ab1de7a030d6cdddae4437714cab10c2ad1614b421e8a6099d85d071'
SPEC={'35':(219,252,'6e2e406080151ddfe851880e40f667c4a3e022b7879eefa1ffbb6b39284f518e'),
      '73':(242,294,'1aec8cb5ae5105c2f3ae0097a3dbfb9a179bd02b92958f9f763e7a33aaf9f8f3')}
def tokens(s):return prepare.inv.normalize(s).split()

def printed(path,key):
    low,high,expected=SPEC[key]
    doc=paras(path)
    assert sha256('\n'.join(doc).encode()).hexdigest()==expected
    page=-1
    text=[];loc=[]
    for ix,s in enumerate(doc):
        # INBA 73, scan 125 right. The typed heading is 343 between 242 and 244.
        if key=='73' and ix==3823:
            assert page==242 and s.strip()=='ص ٣٤٣' and doc[3836].strip()=='ص ٢٤٤'
            page=243
            continue
        m=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',s)
        if m:page=int(m[1]or m[2]);s=s[m.end():]
        if low<=page<=high:
            t=tokens(s)
            text+=t;loc+=[page]*len(t)
    assert set(loc)==set(range(low,high+1))
    return text,loc

def hits(w):
    return [(j,a,w[j+1])for j,a in enumerate(w)if prepare.val(a)==186]

def main(raw,ref,first,second,out):
    _,forms=alphabet(raw)
    _,_,_,ends,ix=next(r for r in records(raw,('BH',))if r[0]=='BH00006')
    w=[forms[i]for i in ix]
    pi_page=[bisect_right(ends,i)+1 for i in range(len(w))]
    assert sha256(ref.read_bytes()).hexdigest()==REF
    blocks=list(map(tokens,paras(ref)))
    assert blocks[-1][:3]==['اين','سند','از']and len(blocks[-1])==24
    blocks=blocks[:-1]
    brl=sum(blocks,[])
    brl_page=[j for j,block in enumerate(blocks,1)for _ in block]
    assert len(w)==26378 and len(brl)==26379
    assert w[:7529]+brl[7529:7530]+w[7530:14528]+brl[14528:14530]+w[14529:]==brl
    assert w[7529]!=brl[7529] and w[14528]==''.join(brl[14528:14530])
    pi=hits(w);official=hits(brl)
    assert len(pi)==len(official)==46
    assert [r[1:]for r in pi]==[r[1:]for r in official]
    leaders=list(csv.DictReader((out/'marks-leaders.csv').open()))
    a=list(map(int,leaders[0]['positions'].split()))
    assert a==[i+1 for i,_,_ in pi[9:33]]
    b=list(map(int,leaders[0]['after'].split()))
    assert b==a[:20]+[18381]+a[20:23]
    assert all(i+1 not in ends for i,_,_ in pi[9:33])
    assert all(brl_page[i]==brl_page[i+1]for i,_,_ in official[9:33])
    assert w[18380:18382]==brl[18381:18383]==['صافيهٴ','منيره']
    assert prepare.val(w[18380])==187 and prepare.val('صافيه')==186
    allrows=[]
    for (i,m,f),(j,_,_)in zip(pi,official):
        allrows.append(dict(number=len(allrows)+1,pi_position=i+1,brl_position=j+1,
            pi_block=pi_page[i],brl_block=brl_page[j],
            pi_boundary=int(i+1 in ends),brl_boundary=int(brl_page[j]!=brl_page[j+1]),
            selected=int(i+1 in a)))
    save(out/'sarraj-places.csv',allrows)
    rows=[]
    for k,doc in [('PI',(w,pi_page)),('BRL',(brl,brl_page)),
                  ('35',printed(first,'35')),('73',printed(second,'73'))]:
        text,loc=doc
        sequence=hits(text)
        if k in ('BRL','PI'):sequence=sequence[9:33]
        else:
            assert len(sequence)==25 and sequence[20][1:]==('صافيه','منيره')
            assert sequence[0][1:]==pi[9][1:]and sequence[-1][1:]==pi[32][1:]
        for n,(j,m,f)in enumerate(sequence,1):
            anchor=n if k in ('BRL','PI')or n<21 else n-1 if n>21 else None
            eq=''if not anchor else int(pi[8+anchor][1:]==(m,f))
            rows.append(dict(source=k,occurrence=n,alignment=anchor or 'extra',block_or_page=loc[j],
                             marker_position=j+1,marker=m,following=f,same_pair=eq))
    save(out/'sarraj.csv',rows)

if __name__=='__main__':main(*map(Path,sys.argv[1:]))
