"""Locate familiar pairs without using the route score. Python 3.12.
python3 -B neighbours.py RAW DATA quran.json jawshan1.html jawshan2.html
"""
import sys,re,json
from pathlib import Path
from collections import defaultdict,Counter
from itertools import pairwise,product
from hashlib import sha256
from study import lists,route,corpus,fold,HERE
from panel import read,write
from importlib.util import module_from_spec,spec_from_file_location
spec=spec_from_file_location('prayer_score',HERE.parent/'five-attributes/score.py')
source=module_from_spec(spec)
spec.loader.exec_module(source)
normalize,text_only=source.normalize,source.text_only

EXCLUDE={'BB00003','BB00016','BB00352'}


def prayer(file,alt=False):
    html=file.read_text()
    if alt:
        a=re.split(r"\(\s*(\d+)\s*\)",text_only(html))[1:]
        records=zip(a[::2],a[1::2])
    else:
        records=re.findall(r'<span class="ayah-num">(\d+)</span>(.*?)(?:<br[^>]*>|</p>)',html,re.S)
    count=0
    for k,r in records:
        count+=1
        assert int(k)==count
        core=normalize(text_only(r)).split('سبحانك يا لا اله',1)[0]
        a=[x.strip().split()[0] for x in (' '+core).split(' يا ')[1:]]
        assert a
        yield 'prayer'+str(count),'P'+str(count),[count],[a]
    assert count==100


def series(raw,quran,first,second):
    for a in ('BH','BB','AB'):
        def inventory():
            meta={z['pin']:z['family'] for z in read(raw/'records.csv')}
            omit={meta[h] for h in EXCLUDE}
            for h,f,lang,where,words in corpus(raw,(a,)):
                if f not in omit:yield h,f,where,words
        yield a,inventory(),False
    def scripture():
        for row in json.loads(quran.read_text()):
            vs=row['verses']
            h='Q'+str(row['id'])
            yield h,h,[x['id'] for x in vs],[x['text'].split() for x in vs]
    yield 'Q',scripture(),False
    yield 'J1',prayer(first),True
    yield 'J2',prayer(second,True),True


def collect(label,feed,allow_bare,lex,targets,lead):
    bare={f:i for i,f in enumerate(lex.form)}
    matches=[]
    freq=Counter()
    units=defaultdict(set)
    clauses=defaultdict(set)
    forms=Counter()
    surface=lex.surface
    emitted=0
    ordinary=Counter()
    allwords=0
    for h,fam,where,paragraphs in feed:
        data=[]
        seq=[]
        for k,words in zip(where,paragraphs):
            for j,t in enumerate(words,1):
                word=route.fold(fold(t))
                key=bare.get(word) if allow_bare and word in bare else surface.get(word)
                if key is not None:
                    forms[key]+=1
                    seq.append((len(data),key))
                data.append((k,j,t))
        allwords+=len(data)
        for (i,x),(j,y) in pairwise(seq):
            edge=(x,y)
            if edge not in targets:continue
            freq[edge]+=1
            units[edge].add(fam)
            if data[i][0]==data[j][0]:clauses[edge].add((h,data[i][0]))
            if j==i+1:freq[edge,'adj']+=1
            if j<=i+6:freq[edge,'near']+=1
        for u,v in [lead,lead[::-1]]:
            indices=[(k,i) for k,(i,x) in enumerate(seq) if x==u]
            dest=[(k,i) for k,(i,x) in enumerate(seq) if x==v]
            for ku,i in indices:
                first=True
                for kv,j in dest:
                    if j<=i:continue
                    ordinary[u,v]+=1
                    if not first and kv>ku+1 and j>i+6:continue
                    a,b,t=data[i]
                    c,d,w=data[j]
                    matches.append(dict(source=label,id=h,family=fam,direction='AB' if u==lead[0] else 'BA',
                            first=f'{a}.{b}',last=f'{c}.{d}',distance=j-i,between=kv-ku-1,
                            near=int(j<=i+6),next=int(kv==ku+1),closest=int(first),
                            first_previous=data[i-1][2] if i and not allow_bare else '',
                            second_previous=data[j-1][2] if j and not allow_bare else ''))
                    first=False
        emitted+=1
    out=[]
    for key in sorted(targets):
        x,y=key
        out.append(dict(source=label,a=lex.form[x],b=lex.form[y],a_total=forms[x],b_total=forms[y],
                  records=emitted,tokens=allwords,instances=freq[key],families=len(units[key]),
                  same_paragraphs=len(clauses[key]),adjacent=freq[key,'adj'],near=freq[key,'near'],
                  unrestricted=ordinary[key] if key in [lead,lead[::-1]] else ''))
    return out,matches


def main(raw,out,quran,j1,j2):
    lex=route.lexicon(lists('BH'))
    def pair(s):return tuple(lex.form.index(x) for x in s.split())
    lead=pair('اعلی رفیع')
    primary={pair(r['remove']) for r in read(out/'loss.csv') if r['group']=='other' and r['kind']=='pair'}
    assert len(primary)==66
    targets=set(primary)
    trios=Counter()
    for r in read(out/'trios.csv'):
        if r['triple'] not in ('10 15 17','6 8 10','15 16 17'):continue
        forms=(r['word1'],r['word2'],r['word3'])
        trios[(r['id'][:2],r['group'],r['triple'],r['order'],*forms)]+=1
        targets.update(pair(a+' '+b) for a,b in pairwise(forms))
    targets|={x[::-1] for x in targets}
    counts=[]
    sites=[]
    for label,feed,allow_bare in series(raw,quran,j1,j2):
        c,m=collect(label,feed,allow_bare,lex,targets,lead)
        for r in c:r['on_route']=int(pair(r['a']+' '+r['b']) in primary)
        counts.extend(c)
        sites.extend(m)
        print(label,len(c),len(m),[(r['instances'],r['near'],r['adjacent'],r['unrestricted']) for r in c
            if pair(r['a']+' '+r['b']) in [lead,lead[::-1]]])
    table=[dict(zip('author group rows order w1 w2 w3 count'.split(),(*key,n))) for key,n in sorted(trios.items())]
    for name,data in [('neighbours',counts),('nearest',sites),('forms',table)]:
        write(out/(name+'.csv'),' '.join(data[0]),data)
    for name,file in zip(['Q','J1','J2'],[quran,j1,j2]):
        print(name,sha256(file.read_bytes()).hexdigest())


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
