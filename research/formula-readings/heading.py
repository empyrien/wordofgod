"""Location of two known numbers. Compare the official anthology and the typed volumes.
python3 -B heading.py ADDITIONAL_XHTML PREP OUT
"""
from page_words import letters,read,write,sys,Path,paras
from collections import Counter,defaultdict
from math import comb
from fractions import Fraction as F
import re
import xml.etree.ElementTree as ET
import hashlib

DIGEST='238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7'


def body(node):
    if node.tag.endswith('}sup'):return ''
    return (node.text or '')+''.join(body(c)+(c.tail or '')for c in node)


def lines(node):
    if node.get('class')=='cf':return
    if node.tag.endswith('}p'):
        yield next((e.get('id')for e in node.iter()if e.get('class')=='sf'),''),body(node).strip()
    else:
        for c in node:yield from lines(c)


def anthology(file):
    data=file.read_bytes()
    assert hashlib.sha256(data).hexdigest()==DIGEST
    i=0
    for node in ET.fromstring(data).iter():
        if node.get('class')!='xc dd':continue
        i+=1
        parts=[(a,t)for a,t in lines(node)if t]
        ids={r.get('id')for r in node.iter()if r.get('id')}
        yield i,parts,ids
    assert i==876


def num(s):
    return ''.join(str(int(c))if c.isdecimal()else c for c in s)


def opening(s):
    return 'bism'if s.startswith('بسمربنا')else 'huwa'if s.startswith('هوالله')else 'other'


def signs(t):
    w=[letters(x)for x in t.split()]
    w=[s for s in w if s]
    positions=[];first=0
    for j,v in enumerate(w):
        if v in ('خادم','الخادم') or (v=='خ'and w[j+1:j+2]==['ادم']):
            positions.append(j)
            if j and w[j-1]in ('اين','هذا'):first=1
    return len(w),int(any(len(w)-j<=120 for j in positions)),int(bool(positions)),first


def describe(file):
    for i,ps,ids in anthology(file):
        for key in ('152','669'):
            parts=[num(t)for _,t in ps]
            standalone=[k for k,s in enumerate(parts)if s==key]
            count=sum(len(re.findall(r'(?<!\d)'+key+r'(?!\d)',s))for s in parts)
            attached=count-len(standalone)
            split=sum(bool(re.search(r'(?<!\d)' + r'\s*'.join(key) + r'(?!\d)',s))and
                        not re.search(r'(?<!\d)'+key+r'(?!\d)',s)for s in parts)
            leading=next((j for j in standalone if j<3 and j+1<len(parts)),None)
            start=leading+1 if leading is not None else 0
            classes=[opening(letters(s))for s in parts]
            if leading is None:start=next((j for j in range(min(len(parts),4))if classes[j]!='other'),0)
            h=classes[start]
            n,late,anywhere,first=signs(' '.join(parts[start:]))
            b=sum(n>=k for k in (100,300,1000))
            yield dict(work=i,first_id=ps[0][0],known=int(bool(ids&{'271106899','639609478','665146823'})),
                key=key,numbers=count,attached=attached,split=split,standalone=len(standalone),
                last=int(len(ps)-1 in standalone),last_contains=int(bool(re.search(r'(?<!\d)'+key+r'(?!\d)',parts[-1]))),
                header=int(leading is not None),location=ps[leading][0]if leading is not None else '',
                pos=leading+1 if leading is not None else '',opening=h,n=n,bin=b,
                last120=late,anywhere=anywhere,explicit=first)


def exact(groups):
    dp={0:F(1)};observed=free=0
    for name,rows in sorted(groups.items()):
        m=len(rows);k=sum(r['header']for r in rows);h=sum(r['last120']for r in rows)
        observed+=sum(r['header']*r['last120']for r in rows)
        if k<m:free+=k
        nxt=defaultdict(F)
        for i in range(max(0,h+k-m),min(h,k)+1):
            q=F(comb(h,i)*comb(m-h,k-i),comb(m,k))
            for a,x in dp.items():nxt[a+i]+=x*q
        dp=nxt
    assert sum(dp.values())==1
    return observed,free,float(sum(a for v,a in dp.items()if v>=observed))


def compare(rows):
    marked={z['work']for z in rows if z['numbers']or z['split']}
    for key in ('152','669'):
        for omit in (0,1):
            cases=[z for z in rows if z['key']==key and not(omit and z['known'])]
            header=[z for z in cases if z['header']]
            other=[z for z in cases if z['work']not in marked]
            groups=defaultdict(list)
            for r in header+other:groups[r['opening'],r['bin']].append(r)
            o,f,p=exact(groups)
            tested=int(len(header)>=10 and f>=5 and 5*sum(z['opening']!='other'for z in header)>=4*len(header)
                       and 2*o>len(header)and p<=.01)
            for name,zz in [('header',header),('unmarked',other),('opening',[r for r in other if r['opening']!='other']),
                            ('any',[r for r in cases if r['numbers']])]:
                yield dict(key=key,omit=omit,group=name,n=len(zz),
                    **{x:sum(r['opening']==x for r in zz)for x in ('bism','huwa','other')},
                    **{x:sum(r[x]for r in zz)for x in ('last120','anywhere','explicit','numbers',
                                                       'attached','split','standalone','last','last_contains')},
                    movable=f,exact=p,passed=tested)


def typed(prep):
    for r in read(prep/'witness-manifest.tsv','\t'):
        v=int(r['witness'])
        if v==28:continue
        page=0;items=[]
        for k,t in enumerate(paras(Path(r['docx']))):
            s=num(t)
            cut=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',s)
            if cut:
                page=int(cut[1]or cut[2]);s=s[cut.end():]
            if s.strip():items.append((page,k,s.strip()))
        flat=' '.join(s for _,_,s in items)
        ix=0
        for p,k,s in items:
            for m in re.finditer(r'(?<!\d)(152|669)(?!\d)',s):
                a=ix+m.start();b=ix+m.end()
                pre=flat[max(0,a-44):a];follow=flat[b:b+70]
                # Keep all uncertain contexts for inspection. No deduplication.
                date=bool(re.search(r'(?:سنة|سنه|ص|صفحه|سال)\s*$',pre)or re.match(r'\s*[-–.]',follow))
                yield dict(volume=v,page=p,paragraph=k,offset=m.start(),key=m[1],alone=int(s==m[1]),
                     date_page_list=int(date),opening=opening(letters(follow)),following=int(bool(follow.strip())),
                     page_zero=int(p==0),prev_number=int(bool(re.search(r'\d\s*$',pre))))
            ix+=len(s)+1


def run(file,prep,out):
    rows=list(describe(file));summary=list(compare(rows));occ=list(typed(prep))
    write(out/'heading-official.csv',rows)
    write(out/'heading-summary.csv',summary)
    write(out/'heading-typed.csv',occ)
    for r in summary:
        if not r['omit']and(r['key']=='152'or r['group']=='any'):print(r)
    print(Counter((r['key'],r['opening'])for r in occ))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
