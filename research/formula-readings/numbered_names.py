"""Map digits by title in unfiltered companion records, without using any expansion.
python3 -B numbered_names.py PREP OUT
"""
from heading import num,letters,read,write,Path,sys,re,paras,Counter
from collections import defaultdict
from functools import cache
from hashlib import sha256

PAGE=re.compile(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)')
TITLES=set(map(letters,'جناب آقا میرزا حضرت حاجی حاج سید شیخ ملا استاد مشهدی حکیم خانم ام اسم حضرت‌عالی آقای'.split()))
FORMAL=set(map(letters,'مسمی موسوم سمی یسمی المدعو'.split()))
SPECIAL={152,669,220}
W=60
norm=cache(letters)


def before(s):
    for kind,terms in [('title',TITLES),('formal',FORMAL),('call',{'يا'})]:
        if s in terms or (s[:1]in ('و','ب')and s[1:]in terms):return kind
    return ''


def books(prep):
    for rec in read(prep/'witness-manifest.tsv','\t'):
        h=rec['witness'];p=0;toks=[];spots=[];off=0;ends=[]
        for j,line in enumerate(paras(Path(rec['docx']))):
            s=num(line)
            m=PAGE.match(s)
            if m:p=int(m[1]or m[2]);s=s[m.end():]
            for word in s.split():
                for a in re.split('([0-9]+)',word):
                    if not a:continue
                    if a.isdecimal():
                        if not 1<=len(a)<=4 or not 1<=int(a)<=1999:continue
                        n=len(toks)
                        hit=before(toks[-1])if n else ''
                        once=before(toks[-2])if n>=2 else ''
                        spots.append(dict(volume=h,page=p,paragraph=j,at=off,value=int(a),
                                          digits=len(a),joined=int(bool(norm(word))),
                                          preceding=hit,earlier=once))
                    elif z:=norm(a):
                        toks.append(z);off+=len(z)
            if ends and ends[-1][0]==off:continue
            if off:ends.append((off,p,j))
        doc=''.join(toks)
        for i,r in enumerate(spots):
            b=r['at']
            s=doc[max(0,b-W):b];t=doc[b:b+W]
            full=int(len(s)==len(t)==W);special=int(r['value']in SPECIAL)
            r.update(id=f'{h}-{i+1}',full=full,control=special,
                     arm='primary'if r['preceding']and not special else
                     'control'if special else 'wider'if r['earlier']else 'other',
                     sha256=sha256((s+'|'+t).encode()).hexdigest())
        yield h,doc,ends,spots
        norm.cache_clear()


def run(prep,out):
    a=[x for h,d,e,rs in books(prep)for x in rs]
    write(out/'numbered-sites.csv',a)
    print(Counter((x['arm'],x['full'])for x in a))
    print(Counter(x['value']for x in a if x['arm']=='primary').most_common(20))
    print(Counter(x['value'] for x in a if x['control']))
    print(Counter(x['preceding']for x in a if x['value']==220))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
