"""Order the Arabic Hidden Words by their own distinctive phrases.
python3 -B hidden.py PRIVATE_SCAN_DIR PREPARED_INVENTORY OUTPUT [PRIVATE_NOTES]
No sort by external number until after identifying the locations.
"""
from pathlib import Path
from bisect import bisect_right
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import accumulate, groupby
from statistics import median_low
import sys

from gather_sites import letters, read, write, doc_words


def hits(texts, target, k=12):
    # Only one occurrence within the whole set of 71, including within
    # an individual passage. All occurrences in the copy are retained.
    by_seed = defaultdict(list)
    for item,s in texts.items():
        for i in range(len(s)-k+1):
            by_seed[s[i:i+k]].append((item,i))
    index = {seed:src[0] for seed,src in by_seed.items() if len(src)==1}
    denom = Counter(no for no,i in index.values())
    matches = defaultdict(list)
    for j in range(len(target)-k+1):
        loc = index.get(target[j:j+k])
        if loc:
            no,i = loc
            matches[no].append((j-i,i))
    for item in texts:
        spans = []
        for start,i in sorted(matches.get(item,[])):
            if not spans or start-spans[-1][-1][0]>8:
                spans.append([])
            spans[-1].append((start,i))
        for span in spans:
            origins = {i for j,i in span}
            yield dict(item=item,letters=len(texts[item]),possible=denom[item],
                       match=len(origins),width=max(origins)-min(origins)+k,
                       start=median_low([a for a,i in span]),first=min(a+i for a,i in span),
                       last=max(a+i+k for a,i in span),low=span[0][0],high=span[-1][0])


def main(folder,raw,out,notes=None):
    texts = {}
    for row in (raw/'forms.tsv').open():
        if row.startswith('BH00386\t'):
            h,n,*words=row.split()
            if int(n)>=3:
                texts[int(n)-2]=letters(''.join(words))
    assert sorted(texts)==list(range(1,72))
    out.mkdir(exist_ok=True)
    allhits=[]
    mapped=[]
    sections=[]
    private=[]
    for v in ['30','36']:
        f=next(r for r in read(folder/'prep/witness-manifest.tsv') if r['witness']==v)
        path=Path(f['docx'])
        assert sha256(path.read_bytes()).hexdigest()==f['sha256']
        tokens=list(doc_words(path))
        s=''.join(map(letters,tokens))
        ix=list(accumulate([len(letters(w)) for w in tokens],initial=0))
        coord=[tuple(int(r[k]) for k in ['word_offset','page','paragraph'])
               for r in read(folder/'prep/coordinates.tsv') if r['witness']==v]
        candidates=list(hits(texts,s))
        counts=Counter(t['item'] for t in candidates)
        leads=[]
        for no in sorted(texts):
            found=sorted([t for t in candidates if t['item']==no],key=lambda r:-r['match'])
            if not found:
                print('Unlocated',v,no)
                continue
            best=found[0]['match']
            rival=found[1]['match'] if len(found)>1 else 0
            for j,t in enumerate(found):
                # An equal winner is never assigned, regardless of location.
                k=max(0,bisect_right(ix,t['start'])-1)
                a=coord[bisect_right(coord,(k,10**8,10**8))-1]
                certain=int(best>=5 and best>2*rival and t['width']>=18)
                r=dict(volume=v,**t,word=k,page=a[1],paragraph=a[2],clusters=counts[no],
                       leader=int(j==0 and best>rival),secure=int(j==0 and certain))
                allhits.append(r)
                if j==0 and best>rival:
                    leads.append(r)
                if j==0:
                    private.append(f"{v} {no} {k} {a} {best} {rival} "+' '.join(tokens[k:k+9]))
        ranked=sorted(leads,key=lambda t:t['start'])
        print(v,'secure',sum(r['secure'] for r in ranked),'of',len(ranked),
              'out of 71. Uncertain', [r['item'] for r in ranked if not r['secure']])
        for i,r in enumerate(ranked):
            mapped.append(dict(rank=i+1,**r))
        for _,g in groupby(enumerate(ranked),key=lambda pair:pair[1]['item']-pair[0]):
            h=list(g)
            sections.append(dict(volume=v,rank=h[0][0]+1,first=h[0][1]['item'],last=h[-1][1]['item'],
                                 count=len(h),secure=sum(r['secure'] for j,r in h),
                                 word=h[0][1]['word'],page=h[0][1]['page']))
    for name,rows in [('all-seeds',allhits),('leaders',mapped),('runs',sections)]:
        write(out/(name+'.csv'),' '.join(rows[0]),rows)
    if notes:
        notes.write_text('\n'.join(private)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
