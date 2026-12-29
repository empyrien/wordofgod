"""Run opening-plan.md on the anchored inventory references.
python3 -B opening.py RAW ADDITIONAL_TABLETS_XHTML OUTPUT
No names, correspondence, or the catalogue itself need be redistributed.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import re,sys
import xml.etree.ElementTree as ET
from booklet import DIGEST,fold,read,write

K=24
LINK=re.compile(r'<a [^>]*?bahai\.org/r/(\d+)[^>]*?>BRL_DA#(\d+)([a-z]?)</a>')
SPECIAL={'BH00235','BH00843'}


def getitems(file):
    assert sha256(file.read_bytes()).hexdigest()==DIGEST
    items=defaultdict(dict)
    addresses=defaultdict(list)
    item=1
    for i,p in enumerate(ET.parse(file).findall('.//{*}p'),1):
        s=' '.join(''.join(p.itertext()).split())
        if s=='* * *':
            item+=1
            continue
        refs=[t.get('id') for t in p if t.get('id')]
        for uid in refs:addresses[uid].append((item,i))
        items[item][i]=(refs[0] if refs else '',fold(s))
    return items,addresses


def overlap(x,y,k=K):
    # One diagonal per offset between the strings. Extending the first matching
    # k-gram on that diagonal is enough for all its subsequent overlapping seeds.
    pos=defaultdict(list)
    for j in range(len(y)-k+1):
        pos[y[j:j+k]].append(j)
    checked={}
    mark=bytearray(len(x))
    back=bytearray(len(y))
    longest=left=right=0
    for i in range(len(x)-k+1):
        for j in pos.get(x[i:i+k],()):
            if checked.get(j-i,0)>i:continue
            t=k
            while i+t<len(x) and j+t<len(y) and x[i+t]==y[j+t]:t+=1
            checked[j-i]=i+t
            mark[i:i+t]=b'\x01'*t
            back[j:j+t]=b'\x01'*t
            if t>longest:
                longest,left,right=t,i+1,j+1
    return mark,back,longest,left,right


def fixtures():
    a,b,m,i,j=overlap('ABCBCAabcdefLOL','ZZBCBCAabcLOLM',3)
    assert (m,i,j)==(8,2,3) and sum(a)==sum(b)==11
    a,b,m,i,j=overlap('ABAB','CABABAB',2)
    assert (m,i,j)==(4,1,2) and sum(a)==4 and sum(b)==6
    a,b,m,i,j=overlap('ا'*33+'ب'+'ا'*27,'ا'*28)
    assert (m,i,j)==(28,1,1) and sum(a)==60 and sum(b)==28


def compare_paras(h,source,paragraphs,out):
    # Repeat the paragraph audit with all paragraphs and a length-first score.
    for i,x in sorted(source.items()):
        result=[]
        for j,(uid,y) in paragraphs.items():
            a,b,m,u,v=overlap(x,y,5)
            result.append((m,sum(a),-j,uid,u,v,len(y)))
        m,c,neg,uid,u,v,n=max(result)
        out.append(dict(id=h,p=i,n=len(x),brl=uid,line=-neg,size=n,
                        longest=m,at=u,there=v,covered5=c))


def rival(x,allitems,skip):
    # Fraction of the same second half covered by a competing complete item.
    scores=[]
    for it,y in allitems.items():
        if it==skip:continue
        a,_,m,i,j=overlap(x,y)
        scores.append((sum(a[len(x)//2:]),m,-it,i,j))
    return max(scores)


def main(raw,file,out):
    fixtures()
    out.mkdir(parents=True,exist_ok=True)
    links=[]
    for r in read(raw/'catalog.csv'):
        if not r['PIN'].startswith('BH'):continue
        found=LINK.findall(r['Publications'])
        assert len(found)==r['Publications'].count('BRL_DA#'),r['PIN']
        for anchor,label,z in found:
            links.append((r['PIN'],anchor,label,z))
    want={h for h,*_ in links}
    src=defaultdict(dict)
    for line in (raw/'forms.tsv').open():
        if line[:7] not in want:continue
        h,p,*w=line.split()
        assert int(p) not in src[h]
        src[h][int(p)]=fold(''.join(w))
    ref,loc=getitems(file)
    complete={j:''.join(v for k,(_,v) in d.items()) for j,d in ref.items()}
    rows=[]
    cases=[]
    for h,anchor,label,z in sorted(links):
        x=''.join(src[h].values())
        place=loc.get(anchor,())
        r=dict(id=h,link=anchor,label=label+z,extract=int(z=='x'),inventory=len(x),
               addresses=len(place),item='',first='',last='',online='',longest='',here='',there='',
               covered='',reverse='',begin800='',after800='',half2='',eligible=0,flag=0,
               rival='',rival_link='',rival_half2='',rival_longest='')
        rows.append(r)
        if len(place)!=1:continue
        it,b=place[0]
        d={j:p for j,p in ref[it].items() if j>=b}
        y=''.join(t for _,t in d.values())
        r.update(item=it,first=b,last=max(d),online=len(y))
        if not x:continue
        a,both,m,i,j=overlap(x,y)
        initial=sum(a[:800])
        n=sum(a[len(x)//2:])
        use=len(x)>=1600 and z!='x'
        flag=int(use and initial>=600 and 10*n<=len(x)-len(x)//2)
        r.update(longest=m,here=i,there=j,covered=sum(a),reverse=sum(both),begin800=initial,
                 after800=sum(a[800:]),half2=n,eligible=int(use),flag=flag)
        if flag or h in SPECIAL:
            compare_paras(h,src[h],d,cases)
        if flag:
            hi,big,neg,_,_=rival(x,complete,it)
            uid=next((u for u,v in ref[-neg].values() if u),'')
            r.update(rival=-neg,rival_link=uid,rival_half2=hi,rival_longest=big)
    print('links',len(rows),'pinned items',len(ref),'anchors',Counter(r['addresses'] for r in rows))
    print('extract, no text, eligible, flagged',Counter((r['extract'],int(not r['inventory']),r['eligible'],r['flag']) for r in rows))
    print('flags',[r['id'] for r in rows if r['flag']])
    write(out/'openings.csv',' '.join(rows[0]),rows)
    write(out/'aligned.csv',' '.join(cases[0]),cases)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
