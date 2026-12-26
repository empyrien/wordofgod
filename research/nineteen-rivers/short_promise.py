"""Check two possible textual parents of BH11432, and count candidate lines.
python3 -B short_promise.py RAW PREP OLDER_TSV OUT [QURAN_JSON]
The search can cross paragraphs within one work or companion but never works.
"""
from two_times import books,write,fold,sys,Path,Counter,defaultdict
from itertools import accumulate
from bisect import bisect_right
import re,json

CUES={
  'promise':'وعدناك','patient':'اصبرحتي','nine':'[يت]قضي(?:من|عن)البيانتسعه',
  'introduction':'هذاما(?:قد)?وعدناك(?:من)?قبلحين',
  'authority':'حللمنيظهرهالله','none':'اعليمنهاذذلك',
  'creatures':'خلقفيقبضته','obedience':'كللهقانتون','next':'كللهقانتونفان',
  'event':'فانلكمبعدحينامرستعلمون',
  'short':'ذلكخلقفيقبضتهوكللهقانتونفانلكمبعدحينامرستعلمون',
  'long':'اعليمنهاذذلكخلقفيقبضتهوكللهقانتونفانلكمبعدحينامرستعلمون',
  'seam':'تسعهف?اذاقلذلكخلقفيقبضته',
  'other':'تسعهف?اذاقلف?تباركالله','blessing':'ف?تباركاللهاحسنالمبدعين'}
PATS={k:re.compile(p) for k,p in CUES.items()}


def all_books(a,b,c,q):
    yield from books(a,b,c)
    for h in json.loads(q.read_text()):
        work='Q%03d'%h['id']
        w=[];loc=[]
        for v in h['verses']:
            for t in v['text'].split():
                z=fold(t.replace('ٰ','ا'))  # dagger alif, as in Q 2.116
                if z:
                    w.append(z)
                    loc.append(v['id'])
        yield dict(author='QU',work=work,family='QU'),w,lambda i:loc[i]


def check(a,b,c,out,q=Path('.work/quran.json')):
    lines=[];near=[];counts=defaultdict(Counter)
    for base,w,ref in all_books(a,b,c,q):
        data={k:base[k] for k in ['author','work','family']}
        r=counts[data['author']]
        r['works']+=1
        r['words']+=len(w)
        s=''.join(w).replace('ة','ه')
        matches={k:[m.start() for m in p.finditer(s)] for k,p in PATS.items()}
        if not any(matches.values()):continue
        pos=list(accumulate(map(len,w),initial=0))
        at=lambda i:bisect_right(pos,i)-1
        for k,hits in matches.items():
            r[k]+=len(hits)
            for ix in hits:
                p=at(ix)
                lines.append(dict(**data,cue=k,word=p+1,at=ref(p),char=ix-pos[p]))
        for x in matches['obedience']:
            for k in ('promise','patient','nine','introduction'):
                for y in matches[k]:
                    if abs(at(x)-at(y))<=500:
                        near.append(dict(**data,cue=k,at=ref(at(y)),obey=ref(at(x)),
                             distance=at(x)-at(y),following=int(x in matches['next'])))
    for k,d in [('lines',lines),('near',near),('counts',[dict(author=z,**{k:r[k]
         for k in ['works','words',*CUES]}) for z,r in sorted(counts.items())])]:
        write(out/('promise-'+k+'.csv'),' '.join(d[0]),d)
        print(k,len(d))
    print('seam',Counter(d['work'] for d in lines if d['cue']=='seam'))
    print('near',Counter(d['work'] for d in near))


if __name__=='__main__':check(*map(Path,sys.argv[1:]))
