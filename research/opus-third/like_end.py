"""Enumerate internal gaps of both observed sizes in the collation.

python3 -B research/opus-third/like_end.py COLLECTION OUT
The two gaps start at working slots 4 and 38. One-based closed positions throughout.
"""
from collections import Counter
from pathlib import Path
import csv
import sys
import lineage
import study as s

# Transcribed last words, by page of Bab-INBA-098.pdf (57 to 60).
RHYME="""الحرمين النسبتين الاولين الشبهتين الاولين الابترين الاولين الطيبين الحرمين الوجهتين الامرين العالمين المشرقين
السنتين نيرين القريتين العالمين الاختين بالخطبتين بقوسين بالقبلتين النشاتين الحجرتين الخاتمين المصدرين الحجلتين الحرمين المشهدين الهاطلين الحرمين المطلعين القمرين الفرقدين القرتين
الاثنتين شمسين الذهبين الذهبين مشرقين المغربين شمسين البدئين الختمين البدعين الغرستين العكستين القتلتين المنكرين| خاشعين الاولين الحمرتين الموقفين المحضرين ورقين الحجتين
بالعكستين العالمين النييرين جرعتين الاثنتين الحجتين الحجتين
"""


def placements(n,a,b,tight=False):
    # Identify a start by the last *retained* slot on its left.
    for i in range(1,n-a):
        for j in range(i+a+1,n-b):
            if tight and any(x<=m<=x+h+1 for (x,h) in [(i,a),(j,b)] for m in (19,48)):  # left anchor to the first retained slot past the skip, inclusive
                continue
            yield i,i+a,j,j+b


def main(collection,out):
    later=lineage.later(collection)
    n=len(later['print'])
    assert n==62 and set(later['print'])-set(later['pi'])=={4,5,38}
    raw=s.normalize(RHYME).split()
    keys=[next(t for t in reversed(line[1] or line[0])) for line in later['print'].values()]
    assert [s.match_key(w)[0] for w in raw]==keys
    assert len(list(placements(6,1,2)))==1 and not list(placements(5,2,1))
    assert (3,5,37,38) in list(placements(n,2,1,True))
    out.mkdir(parents=True,exist_ok=False)
    with (out/'placements.csv').open('w') as f,(out/'jumps.csv').open('w') as g:
        wr=csv.writer(f,lineterminator='\n')
        jr=csv.writer(g,lineterminator='\n')
        wr.writerow('ending,gaps,avoid_19_and_48,none,one,both,total,fraction'.split(','))
        jr.writerow('ending,before,last_missing,first_after,matched'.split(','))
        for kind,w in [('word',raw),('key',keys),('last4',[u[-4:] for u in raw]),('last3',[u[-3:] for u in raw])]:
            jumps={(i,i+k) for k in (1,2) for i in range(1,n-k) if w[i-1]==w[i+k-1]}
            assert {(3,5),(37,38)}<=jumps
            for i,j in sorted(jumps):
                jr.writerow([kind,i,j,j+1,w[i-1]])
            for tight in (False,True):
                for label,sizes in [('2+1',[(2,1)]),('1+2',[(1,2)]),('either',[(2,1),(1,2)])]:
                    counts=Counter(int((i,k) in jumps)+int((j,t) in jumps)
                                   for a,b in sizes for i,k,j,t in placements(n,a,b,tight))
                    total=sum(counts.values())
                    wr.writerow([kind,label,int(tight),counts[0],counts[1],counts[2],total,counts[2]/total])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
