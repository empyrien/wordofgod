"""Scan the inventory for explicit titles, the plural probes, and the numbered lines.
python3 -B titles.py RAW OFFICIAL_XHTML OUTPUT [PRIVATE_CONTEXTS]
Only positions and measurements go to OUTPUT. Optional inspection notes must remain local.
"""
from bisect import bisect_right
from collections import Counter,defaultdict
from difflib import SequenceMatcher
from itertools import accumulate, groupby
from pathlib import Path
import re,sys

from gather_sites import HERE,letters,write
from novelty import edit_substring
sys.path.insert(0,str(HERE.parent/'bilingual'))
from shared_addresses import parse_source,read_parts

TITLE=re.compile(r'كلم(?:ات|[تهةي])(?:ال)?مكنون[هة]?')
LINES=re.compile(r'(?:سطر(?:هشتم|اول|سيم|سوم)|اسطرقدس|لوح(?:پنجم|ياقوتي)|'
                 r'السطر(?:الاول|الثالث|الثامن)|اللوح(?:الياقوتي|الخامس))')
LINKS={20:8,38:1,50:3}


def label(i):
    if i in LINKS:
        return 'L'+str(LINKS[i])
    return 'P'+str(i-sum(i>k for k in LINKS))


def rows(raw):
    def split():
        for line in (raw/'forms.tsv').open():
            if not line.strip():continue
            p,n,*w=line.split()
            yield p,int(n),w
    for pin,g in groupby(split(),lambda r:r[0]):
        addresses=[]
        words=[]
        tokens=[]
        for _,n,w in g:
            for j,v in enumerate(w):
                x=letters(v)
                if x:
                    tokens.append(x)
                    words.append(v)
                    addresses.append((n,j+1))
        if words:
            yield pin,words,''.join(tokens),list(accumulate(map(len,tokens),initial=0)),addresses


def source(raw,xhtml):
    parts=read_parts(parse_source('hidden_words',xhtml))
    # Separate heading paragraphs, even where an XML container includes them.
    data={}
    diff=[]
    basis={('P' if h=='BH00113' else 'A',int(n)):letters(''.join(w))
           for line in (raw/'forms.tsv').open() if line.startswith(('BH00113\t','BH00386\t'))
           for h,n,*w in [line.split()]}
    for lang,key in [('ar','A'),('fa','P')]:
        for i,(address,body) in enumerate(parts[lang],1):
            tag=key+str(i)
            data[tag]=letters(''.join(body))
            n=next(n+1 for n in range(1,86) if label(n)==tag) if key=='P' else i+2
            official=letters(''.join(address+body))
            pi=basis[key,n]
            diff.append(dict(item=tag,paragraph=n,source_letters=len(official),inventory_letters=len(pi),
                              identical=int(official==pi)))
    for i,line in LINKS.items():
        diff.append(dict(item='L'+str(line),paragraph=i+1,source_letters='',
                         inventory_letters=len(basis['P',i+1]),identical=''))
    return data,diff


def find_probes(phrases,s):
    for tag,body in phrases.items():
        loci=[body[:12],body[12:24],body[-24:-12],body[-12:]]
        assert len(body)>=48 and len(set(loci))==4
        hits=[[m.start() for m in re.finditer('(?='+k+')',s)] for k in loci]
        if any(hits):
            quality=sum(bool(x) for x in hits)
            nonoverlap=any(abs(a-b)>=12 for i,xx in enumerate(hits) for yy in hits[i+1:]
                           for a in xx for b in yy)
            positions=sorted(set(k for v in hits for k in v))
            yield tag,quality,int(nonoverlap),hits,positions


def score(queries,s,ix,a,b,middle):
    # Best whole-body distance and best exact consecutive match are separate
    # measurements. The latter also records the position of a short quotation.
    section=s[ix[a]:ix[b]]
    matcher=SequenceMatcher(b=section,autojunk=False)
    by=defaultdict(list)
    for tag,q in queries.items():
        matcher.set_seq1(q)
        u,v,w=matcher.find_longest_match()
        cost=edit_substring(q,section)
        offset=ix[a]+v
        word=bisect_right(ix,offset)-1
        row=dict(item=tag,letters=len(q),distance=cost,span=w,
                 start_in_body=u,word=word,signed_offset=word-middle,letter=offset)
        by[tag[0]].append(row)
    for key,items in by.items():
        closest=min(items,key=lambda v:v['distance']/v['letters'])
        longest=max(items,key=lambda v:v['span'])
        for r in items:
            if r==closest or r==longest or r['span']>=12 or r['distance']*5<=r['letters']:
                yield dict(**r,longest=int(r==longest),closest=int(r==closest))


def main(raw,path,out,local=None):
    queries,mapping=source(raw,path)
    out.mkdir(exist_ok=True,parents=True)
    probes={tag:queries[tag] for tag in ['A66','A68','A69']}
    notes=[]
    found=[]
    lines=[]
    partial=[]
    windows=[]
    count=Counter()
    for pin,w,s,ix,which in rows(raw):
        count[pin[:2]]+=1
        def coord(j):
            k=bisect_right(ix,j)-1
            n,i=which[k]
            return dict(pin=pin,paragraph=n,within=i,word=k)
        def excerpt(k,n,m):
            return ' '.join(w[max(0,k-n):k])+' | '+' '.join(w[k:k+m])
        for m in TITLE.finditer(s):
            c=coord(m.start())
            k=c['word']
            end=bisect_right(ix,m.end()-1)
            a,b=max(0,k-130),min(len(w),end+130)
            id='T%03d'%(len(found)+1)
            found.append(dict(ref=id,**c,left=a,right=b,phrase_length=m.end()-m.start()))
            windows.extend(dict(ref=id,**u) for u in score(queries,s,ix,a,b,k))
            notes.append(f"{id} {pin} {which[k]} "+excerpt(k,45,85))
        for m in LINES.finditer(s):
            c=coord(m.start())
            k=c['word']
            id='L%03d'%(len(lines)+1)
            lines.append(dict(ref=id,**c,form=m[0]))
            notes.append(f"{id} {pin} {which[k]} "+excerpt(k,10,16))
        for tag,n,enough,hits,offsets in find_probes(probes,s):
            first=coord(offsets[0])
            id='Q%03d'%(len(partial)+1)
            partial.append(dict(ref=id,**first,item=tag,probes=n,nonoverlap=enough,
                                first=' '.join(map(str,hits[0])),second=' '.join(map(str,hits[1])),
                                third=' '.join(map(str,hits[2])),last=' '.join(map(str,hits[3]))))
            notes.append(f"{id} {tag} {pin} {n} "+excerpt(first['word'],16,37))
    print('records',count, 'title',Counter(r['pin'][:2] for r in found),
          'lines',len(lines),'probes',len(partial),flush=True)
    for name,data in [('segments',mapping),('references',found),('reference-scores',windows),
                      ('lines',lines),('probes',partial)]:
        write(out/(name+'.csv'),' '.join(data[0]),data)
    if local:local.write_text('\n'.join(notes)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
