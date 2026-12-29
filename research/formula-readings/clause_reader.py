"""Reconstruct the private panel. Save only its public positions in the repository."""
import random
from page_words import sys,Path,read,letters,write


def choose(raw):
    lang={r['PIN']:r['Language']for r in read(raw/'catalog.csv')}
    src={};target=[]
    for s in (raw/'forms.tsv').open():
        if not s.startswith('BH'):continue
        h,p,*w=s.split()
        if h=='BH09524':
            if p=='2':target.extend(w[-6:])
            if p=='3':target.extend(w[:16])
        elif lang[h]=='Ara' and len(w)>=33 and h not in src:
            src[h]=(int(p),w)
    assert len(target)==22 and letters(target[9])=='افرحن' and letters(target[10])=='عن'
    items=[('BH09524',3,-5,'parallel',target)]
    rnd=random.Random(61322)
    for i,h in enumerate(rnd.sample(sorted(src),15)):
        p,w=src[h];n=33 if i<7 else 22
        j=rnd.randrange(len(w)-n+1)
        items.append((h,p,j+1,'removed' if i<7 else 'untouched',w[j:j+n]))
    rnd.shuffle(items)
    for i,(h,p,a,kind,w) in enumerate(items,1):
        v=[letters(s)for s in w]
        assert all(v)
        m=dict(item='C%02d'%i,pin=h,p=p,start=a,kind=kind)
        yield m,v[:10],v[10:-12],v[-12:]


if __name__=='__main__':
    data=list(choose(Path(sys.argv[1])))
    write(Path(sys.argv[2])/'page-reader.csv',[m for m,*_ in data])
    if len(sys.argv)>3:
        with Path(sys.argv[3]).open('x')as f:
            for m,left,_,right in data:print(m['item'],*left,'|',*right,file=f)
