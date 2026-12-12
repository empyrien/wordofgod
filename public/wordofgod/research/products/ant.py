"""Predeclared ordered subsequences, and descriptive checks of repeated lists."""
from pathlib import Path
from itertools import combinations
from bisect import bisect_right
import re, argparse, sys
sys.dont_write_bytecode=True
from products import normalize,load,save,Counter
ORDER='الملكوت الجبروت اللاهوت الياقوت الناسوت الجلال الجمال الكمال الفضال الامثال العدال الاجلال الاستقلال الاستجلال الامتناع الارتفاع الانقطاع الاقتدار الابتهاج'.split()
ALL=ORDER+['الفعال']
D={s:i for i,s in enumerate(ALL,1)}
PAT=re.compile(r'(?<!\S)و?('+'|'.join(ORDER[:5])+r')(?= |$)')
RUBY=re.compile(r'(?<!\S)و?القوة و ?الياقوت(?= |$)')
LISTS=[(3362,3362),(3364,3364),(3366,3367),(3368,3369),(3372,3372)]

def minspans(items,pattern):
    # Each possible starting location, followed by the earliest possible continuations.
    out=[]
    for i,(s,n) in enumerate(items):
        if n!=pattern[0]:continue
        seq=[s]
        for t,x in items[i+1:]:
            if t-s>=80:break
            if x==pattern[len(seq)]:seq.append(t)
            if len(seq)==len(pattern):out.append(seq);break
    return out

def literal(p):
    w=normalize(p).split()
    return [D[z]for j,z in enumerate(w)if z in D and j and w[j-1]=='و']

def compare(ps):
    lists=[literal(' '.join(ps[a-1:b]))for a,b in LISTS]
    refs={'proposed':list(range(1,20)),'first':lists[0],'second':lists[1],
          'raw_union':[20 if x==9 else x for x in range(1,20)],'weekdays':[6,7,8,9,11,14,13]}
    out=[]
    for t in lists:
        scores={}
        for name,seq in refs.items():
            v=t if name!='weekdays' else [x for x in t if x in seq]
            scores[name]=dict(equal=seq==v,in_place=sum(a==b for a,b in zip(v,seq)),length=len(v),
                membership=len(set(v)&set(seq)),missing=sorted(set(seq)-set(v)),other=sorted(set(v)-set(seq)))
        out.append(dict(sequence=t,scores=scores))
    return out

def positions(s,spans):
    starts=[-1]+[m.start()for m in re.finditer(' ',s)]
    return [(bisect_right(starts,m.start()),D[m[1]])for m in spans]

def main(folder):
    groups=[t for i in (3,4,5) for t in combinations(range(1,6),i)]
    scans=[];counts=Counter()
    for k,ps in load(folder):
        if k[:2]not in ('BB','BH'):continue
        counts[k[:2]]+=1
        if k=='BB00003':tab=compare(ps)
        t=[normalize(p)for p in ps]
        s=' '.join(x for x in t if x)
        m=list(PAT.finditer(s))
        ruby=list(RUBY.finditer(s))
        if len(m)<3 and not ruby:continue
        starts=[];n=0
        for p in t:starts.append(n+1);n+=len(p.split())
        items=positions(s,m)
        hits={}
        for h in groups:
            seq=minspans(items,h)
            if seq:hits[''.join(map(str,h))]=seq
        pair=[s.count(' ',0,p.start())+1 for p in ruby]
        if hits or pair:
            loc={seq[0] for v in hits.values() for seq in v}|set(pair)
            scans.append(dict(pin=k,spans=hits,pair=pair,paragraphs=[[j,bisect_right(starts,j)]for j in sorted(loc)]))
    return dict(endings=ALL,gate=tab,documents=counts,results=sorted(scans,key=lambda t:t['pin']))

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    data=main(args.folder)
    save('ant.json',data,args.write)
    print([x['sequence']for x in data['gate']])
    for by in ('BB','BH'):
        a=[r for r in data['results']if r['pin'].startswith(by)]
        print(by,len(a),[r['pin'] for r in a if r['pair']],Counter(k for r in a for k in r['spans']))
