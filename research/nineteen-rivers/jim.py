"""Can an explicit citation and a two-initial address identify a particular Tablet?
python3 -B jim.py RAW PREP OLDER_TSV OUT
"""
from bisect import bisect_left,bisect_right
from collections import Counter
from itertools import accumulate
from pathlib import Path
import re,sys
from cry import books,read,write,fold


TARGET='الست ابن علي بالحق اما سميت بالحسين في جبروت الله المهيمن'
QUERIES={'question':TARGET,'first':'ابن علي بالحق','second':'سميت بالحسين',
         'phrase':'جيم از اهل كاف','jim':'حرف جيم','jamar':'حرف الجيم',
         'initials':'جناب ج ع ف ر','location':'في الكاظم',
         'a':'العزيز الكريم و اما قرات','b':'المتعالي القدير و اما قرات'}


def roster(raw,out):
    groups=Counter()
    people=[]
    text={q['pin']:int(q['words']) for q in read(raw/'records.csv')}
    for q in read(raw/'catalog.csv'):
        h=q['PIN']
        if h[:2]!='BH':continue
        name=q['Recipient'].strip().lower()
        place=q['Place'].strip().lower()
        k=place.startswith('k')
        true=k and not place.startswith('kh')
        j=bool(re.search(r'\bj(?!inab)',name))
        raw_j=bool(re.search(r'\bjim\b',name))
        both=bool(name and place)
        groups['BH']+=1
        groups['has_recipient']+=bool(name)
        groups['has_place']+=bool(place)
        groups['has_both']+=both
        groups['K_or_Kh']+=k
        groups['K']+=true
        groups['marked_J']+=raw_j
        groups['broad_J']+=j
        if not (j and k):continue
        people.append(dict(work=h,words=text.get(h,0),excerpt=q['Extract'],period=q['Period'],
                           recipient=q['Recipient'],place=q['Place'],K=int(true),jim=int(raw_j)))
        groups['broad_J_K_or_Kh']+=1
        groups['broad_J_K']+=true
        groups['marked_J_K']+=true and raw_j
        groups['marked_J_K_before_Akka']+=true and raw_j and q['Period'][:1] in 'ABCDEF' and bool(q['Period'])
    write(out/'jim-addresses.csv',' '.join(people[0]),people)
    return groups


def run(raw,prep,older,out):
    n=roster(raw,out)
    keys={k:fold(z) for k,z in QUERIES.items()}
    assert all(' ' not in z and z for z in keys.values())
    hits=[]
    for base,w,ref in books(raw,prep,older):
        h=base['work']
        a=base['author']
        n['records_'+a]+=1
        n['words_'+a]+=len(w)
        s=''.join(w)
        offsets=None
        for k,t in keys.items():
            if t not in s:continue
            if offsets is None:offsets=list(accumulate(map(len,w),initial=0))
            for m in re.finditer(t,s):
                i=bisect_right(offsets,m.start())-1
                j=bisect_left(offsets,m.end())-1
                before=s[offsets[i]:m.start()]
                after=s[m.end():offsets[j+1]]
                allowed=before in ('','و','ف') and not after
                tail=''.join(w[j+1:j+7])
                suffix='A' if tail.startswith(fold('العزيز الكريم')) else (
                       'B' if tail.startswith(fold('المتعالي القدير')) else '-')
                hits.append(dict(query=k,group=a,work=h,first=ref(i),last=ref(j),
                      token_start=i+1,token_end=j+1,joined_left=len(before),joined_right=len(after),
                      outside=int(allowed),ending=suffix if k=='question' else ''))
                n[k+'_'+a]+=1
    write(out/'jim-text.csv',' '.join(hits[0]),hits)
    total=[dict(key=k,count=v) for k,v in sorted(n.items())]
    write(out/'jim-counts.csv','key count',total)
    print(n)
    for q in hits:
        if q['query'] in ('question','phrase','second'):print(q['query'],q['work'],q['first'],q['ending'])


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
