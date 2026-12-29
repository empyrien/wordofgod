"""Local readings, with the words themselves confined to the private working directory.

From the repository root, pass RAW OUT PRIVATE. No copying across records.
Offset 1 is the first token of a paragraph.  The separate within-work index starts at 0.
"""
from bisect import bisect_left, bisect_right
from collections import Counter,defaultdict
from functools import lru_cache
import csv
import gzip
from itertools import groupby
import io
import re
import sys
from pathlib import Path

from gather_sites import letters, read, write

PLAIN = dict(W='ماء مياه', M='لبن البان حليب', H='عسل', V='خمر خمرة خمور')
FA = dict(W='آب', M='شیر', H='انگبین', V='باده')
CLITICS = 'و ف ب ل ك وب فب وك فك ول فل ال وال فال بال كال وبال فبال وكال فكال لل ولل فلل'.split()
TABLE = {letters(p+w):k for k,g in PLAIN.items() for w in g.split() for p in ['']+CLITICS}
TABLE.update({letters(p+w):k for k,g in FA.items() for w in g.split() for p in ('','و')})
assert 'باب' not in TABLE and 'بشير' not in TABLE
# Substrings can include other senses of mission and personal names.
# Interpret the surrounding Arabic or Persian separately.
STRONG = dict(name=r'محمد',prophecy=r'نبو[ةهت]',mission=r'بعث[ةهت]|رسال[ةهت]')
ADD = dict(ahmad='احمد',messenger=r'رسول|پيامبر|پيغمبر',ghadir='غدير',
           recognition=r'اقرار|اعتراف|تصديق',unity=r'توحيد|وحداني')
REGEX = {k:re.compile(p) for k,p in {**STRONG,**ADD}.items()}
KNOWN = {'BB00022','BB00007','BB00067','BB00247','BH00084','BH01787'}
FOUR = re.compile('الكتابوالسن[ةه]والاجماعوالعقل')


@lru_cache(None)
def token(w):
    x = letters(w)
    return x, TABLE.get(x), tuple(k for k,r in REGEX.items() if r.search(x))


def iter_texts(raw):
    with (raw/'forms.tsv').open() as f:
        for h,lines in groupby((s for s in f if s.startswith(('BB','BH'))), lambda s:s.split('\t',1)[0]):
            data,pp,tt=[],[],[]
            for s in lines:
                key,n,*ww = s.rstrip('\n').split('\t')
                if not ww or ww==['']:
                    continue
                assert h==key and all(ww), (key,n)
                data.extend(ww)
                tt.extend(range(1,len(ww)+1))
                pp.extend([int(n)]*len(ww))
            if data:
                yield h, data, list(zip(pp,tt))


def local(ids, lo, hi):
    return ids[bisect_left(ids,lo):bisect_right(ids,hi)]


def compact(i,j):
    return f'{i}.{j}'


def output_gz(path,fields,rows):
    with path.open('wb') as raw, gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as gz:
        with io.TextIOWrapper(gz,encoding='utf-8',newline='') as f:
            ww=csv.writer(f,lineterminator='\n')
            ww.writerow(fields.split())
            ww.writerows(rows)


def collect(raw, out, private):
    out.mkdir(exist_ok=True,parents=True)
    private.mkdir(exist_ok=True,parents=True)
    rows, guesses,review,contexts,four = [], [], [], [], []
    counts=Counter()
    for h,d,positions in iter_texts(raw):
        counts[h[:2]]+=len(d)
        parts,ids,tags=zip(*(token(w) for w in d))
        seen=[i for i,t in enumerate(ids) if t]
        cues=[i for i,t in enumerate(tags) if t]
        focus = defaultdict(set)
        for i in seen:
            near=local(seen,i-80,i+80)
            multi=any(ids[x]!=ids[i] for x in near)
            args=local(cues,i-24,i+24)
            strong=[j for j in args if set(tags[j]).intersection(STRONG)]
            if strong and (multi or ids[i]=='M'):
                focus[i].add('signal')
            features=[' '.join(f'{t}@{j-i:+}' for j in args for t in tags[j]),
                      len(strong),int(multi),int(h in KNOWN)]
            rows.append([h,*positions[i],i,ids[i],*features])
            # Include all four in the same span, even with repeats between them.
            run=local(seen,i,i+150)
            if len({ids[x] for x in run})==4:
                for x in run:
                    focus[x].add('four')
        for j in cues:
            strong=set(tags[j]).intersection(STRONG)
            if not strong:continue
            options=local(seen,j-24,j+24)
            if not options:continue
            shortest=min(abs(j-x) for x in options)
            tied=[i for i in options if abs(i-j)==shortest]
            guesses.append([h,*positions[j],j,' '.join(sorted(strong)),shortest,''.join(ids[i] for i in tied),
                            ' '.join(str(i-j) for i in tied),int(h in KNOWN)])
        text=''.join(parts)
        if FOUR.search(text):
            offsets=[0]
            for x in parts:offsets.append(offsets[-1]+len(x))
            for q in FOUR.finditer(text):
                a=bisect_right(offsets,q.start())-1
                b=bisect_right(offsets,q.end()-1)-1
                four.append(dict(pin=h,start=compact(*positions[a]),end=compact(*positions[b]),i=a,j=b,
                                 jurists=int('فقهاء' in ''.join(parts[max(0,a-70):b+71]))))
                contexts.append(f'J{len(four)} {h} {compact(*positions[a])} '+' '.join(d[max(a-50,0):b+51]))
        blocks=[]
        for i in sorted(focus):
            a,b=max(i-24,0),min(i+25,len(d))
            if blocks and blocks[-1][1]>=a:
                blocks[-1][1]=b
                blocks[-1][2].append(i)
            else:
                blocks.append([a,b,[i]])
        for a,b,ff in blocks:
            row=dict(id=len(review)+1,pin=h,prior=int(h in KNOWN),
                     start=compact(*positions[a]),end=compact(*positions[b-1]),
                     called=''.join(ids[i] for i in ff),all_in_view=''.join(ids[i] or '' for i in range(a,b)),
                     triggers=' '.join(sorted(set.union(*(focus[i] for i in ff)))),
                     direct=' '.join(compact(*positions[i]) for i in ff))
            review.append(row)
            marked=' '.join(('['+d[i]+']' if ids[i] else '{'+d[i]+'}' if set(tags[i]).intersection(STRONG) else d[i])
                            for i in range(a,b))
            contexts.append(f"{row['id']} {h} {row['start']} {row['called']} "+marked)
    assert counts==Counter(BB=1639670,BH=4516307),counts
    output_gz(out/'liquids.csv.gz','pin para word i drink signals primary pair80 prior', rows)
    output_gz(out/'nearest.csv.gz','pin para word i signal distance closest offsets prior',guesses)
    write(out/'review.csv','id pin prior start end called all_in_view triggers direct',review)
    write(out/'jurists.csv','pin start end i j jurists',four)
    (private/'rivers.txt').write_text('\n'.join(contexts)+'\n')
    print('Liquids, guesses, review, groups',len(rows),len(guesses),len(review),len(four))


if __name__=='__main__':
    collect(*map(Path,sys.argv[1:]))
