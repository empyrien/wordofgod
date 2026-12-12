"""Directions to other texts, immediate neighbours, and attribution controls."""
from pathlib import Path
import argparse,bisect,collections,hashlib,json,re,sys
HERE=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(HERE.parent/'attestations'))
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from quotations import load,clean
from windows import quran,normalize

INDEX='BB00128'
SIGNS=('قبل','بعد','پس','پيش','سپس','تلو','عقب','عقيب','يلي','تلي','يليه','تليه','يلوه','يليها','تليها')
S=re.compile(r'^[وف]?('+'|'.join(SIGNS)+')$')
B=re.compile(r'^(?:[وف]?[بكل]?(?:ال)?|لل)(قران|فرقان|بيان|سوره|سورة|ايه|اية|ايات)$')
MARK=re.compile(r'^(?:ال)?(كلمه|كلمة|كلمات|ذكر|حرف|حروف|لفظ|اسم|اسما|اسماء|ايه|اية|ايات|سوره|سورة)$')
REL=re.compile(r'^[وفب]?(?:ال)?(?:اسم|اب|جد|والد)(?:ه|ي|ها|نا|ك|كم|اه|يه|يهما|هما)?$|^(?:[وف])?ابراهيم$')
Q={'قران','فرقان'}
NEG={'قبل','پيش'}
def stream(ps):
    words=[]; refs=[]; loc=[]; letters=[]
    for j,p in enumerate(ps,1):
        ws=normalize(p.replace('ۥ','').replace('ۦ','')).split()
        words.extend(ws)
        refs.extend([j]*len(ws))
        for w in ws:
            loc.append(len(letters))
            letters.extend(w.translate(str.maketrans('ؤئةء','ويها')))
    return words,refs,loc,''.join(letters)


def verse_map(q):
    d=collections.defaultdict(list)
    for (u,v),row in q.items():
        for i in range(len(row)):
            for w in range(1,min(3,len(row)-i)+1):
                d[tuple(row[i:i+w])].append([u,v,i+1,row[i-1] if i else '',
                                                 row[i+w] if i+w<len(row) else ''])
    return d


def fragments(seq):
    out=collections.defaultdict(list)
    for i in range(0,len(seq)-25,25):
        out[seq[i:i+26]].append(i)
    return out


def overlaps(text,source,seeds):
    spans=set()
    for i in range(len(text)-25):
        for j in seeds.get(text[i:i+26],()):
            a,b=i,j
            while a and b and text[a-1]==source[b-1]:
                a-=1;b-=1
            n=i+26-a
            while a+n<len(text) and b+n<len(source) and text[a+n]==source[b+n]:
                n+=1
            if n>=50:spans.add((a,b,n))
    return sorted(spans)


def positive_control(ix,q):
    # Restore only the two words in the first independently checked reading.
    w=ix[0].copy()
    i=w.index('اباه',w.index('ابراهيم',1100))+1
    assert w[i:i+5]==['كلمة','نظر','الله','في','القران']
    w[i:i+2]=['بعد','كلمة','نصر']
    assert S.fullmatch(w[i]) and MARK.fullmatch(w[i+1]) and B.fullmatch(w[i+5])[1] in Q
    return {'start':i+1,'from':{str(n):q[tuple(w[i+2:i+2+n])] for n in (1,2,3)}}


def scan(root,path):
    q=verse_map(quran(path))
    control={p:q[tuple(p.split())]for p in ['نصر الله','نظر الله','بنصر الله','نصر من الله','نصرالله','فتح الله','الفتح','والفتح']}
    ix=stream(dict(load(root,[INDEX]))[INDEX])
    assert ix[3]==clean(' '.join(dict(load(root,[INDEX]))[INDEX]).replace('ۥ','').replace('ۦ',''))
    seeds=fragments(ix[3])
    flags=[];hits=[];kins=[];phrases=[];wide=[];tot=collections.Counter()
    for k,ps in load(root):
        if k[:2] not in ('BB','BH'):continue
        w,r,loc,t=stream(ps)
        tot[k[:2]]+=1
        if k!=INDEX:
            for a,b,n in overlaps(t,ix[3],seeds):
                hits.append([k,r[bisect.bisect_right(loc,a)-1],a+1,
                             ix[1][bisect.bisect_right(ix[2],b)-1],b+1,n])
        for m in re.finditer('(?:نصر|نظر)الله',t):
            i=bisect.bisect_right(loc,m.start())-1
            j=bisect.bisect_right(loc,m.end()-1)-1
            relatives=[h-i for h in range(max(0,i-28),min(len(w),j+29)) if REL.fullmatch(w[h])]
            if relatives:kins.append([k,r[i],i+1,m[0],relatives])
        for i,x in enumerate(w):
            sign=S.fullmatch(x)
            if not sign:continue
            left=max(0,i-12);right=min(len(w),i+13)
            books=[[a-i,m[1]] for a in range(left,right) if (m:=B.fullmatch(w[a]))]
            z=i+1
            if w[z:z+1]==['از']:z+=1
            marker=w[z] if z<len(w)and MARK.fullmatch(w[z]) else ''
            if marker:z+=1
            if not marker and not books:continue
            record=[k,r[i],i+1,sign[1],marker,books]
            flags.append(record)
            if not any(b in Q for _,b in books):continue
            if marker:wide.append(record)
            for n in range(1,min(3,len(w)-z)+1):
                s=tuple(w[z:z+n])
                if s not in q:continue
                positions=q[s]
                direction=3 if sign[1] in NEG else 4
                candidates=sorted({row[direction]for row in positions if row[direction]})
                adjacent=(w[i-1] if i else '') if direction==3 else (w[z+n] if z+n<len(w) else '')
                phrases.append([k,r[i],i+1,n,' '.join(s),len(positions),len(candidates),
                                adjacent in candidates,candidates if len(candidates)<=6 else []])
    return {'restored':positive_control(ix,q),'control':control,'records':dict(tot),'index_matches':hits,'family':kins,
            'directions':flags,'marked_q':wide,'anchors':phrases}


def save(obj,write):
    raw=(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
    out=HERE/'screen.json'
    if write:out.write_bytes(raw)
    if out.read_bytes()!=raw:raise ValueError('output changed')
    print(hashlib.sha256(raw).hexdigest(),len(raw))
    for k,row in obj.items():
        if k not in ('control','records','restored'):
            print(k,len(row),collections.Counter(a[0][:2]for a in row))
    print('strict',obj['marked_q'][:15])
    print('index',sorted(obj['index_matches'],key=lambda r:-r[-1])[:10])


if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('collection',type=Path)
    args.add_argument('quran',type=Path)
    args.add_argument('--write',action='store_true')
    p=args.parse_args()
    save(scan(p.collection,p.quran),p.write)
