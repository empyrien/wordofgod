"""Prepare actual unmarked lines, with the key in a separate structure."""
import unicodedata,re,csv,sys
from pathlib import Path
from collections import defaultdict,Counter
from hashlib import sha256
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'after-nineteen'))
from stream import alphabet,records
N=999
SIDES=('history','grammar')
LETTERS='ابتثجحخدذرزسشصضطظعغفقكلمنهويء'
MAP=str.maketrans('أإآٱؤئىةۀکیہپچژگڤک','ااااوييههكيهبجزكفك')
CLEAR=re.compile('[^'+LETTERS+']')

def norm(s):
    return CLEAR.sub('',unicodedata.normalize('NFKC',s).translate(MAP))

def rows(file):
    with file.open()as f:yield from csv.DictReader(f,delimiter='\t' if file.suffix=='.tsv'else ',')

def save(file,rs):
    with file.open('w',newline='')as f:
        z=csv.DictWriter(f,fieldnames=list(rs[0]),lineterminator='\n');z.writeheader();z.writerows(rs)

def ab(raw):
    _,v=alphabet(raw)
    v=[norm(t)for t in v]
    for p,f,l,b,w in records(raw,('AB',)):
        if l!='ar' or not w:continue
        for a,z in zip([0]+b,b):
            if a<z:yield ' '.join(v[x]for x in w[a:z])

def edit(s,t):
    a=list(range(len(t)+1))
    for x in s:
        b=[a[0]+1]
        for j,y in enumerate(t):
            b.append(min(a[j]+(x!=y),a[j+1]+1,b[-1]+1))
        a=b
    return a[-1]

def material(part):
    """Keep only single letters and exact normalized offsets for the manuscript reading."""
    lookup={'15a':31,'15b':32}
    older={(lookup[r['leaf']],int(r['line'])):(norm(r['inside_right']),norm(r['inside_left']))
           for r in rows(HERE.parent/'formula-readings/data/vertical-letters.csv')if r['reader']=='reserve'}
    pages=defaultdict(list);key=defaultdict(list);checks=[]
    for r in rows(HERE/f'data/{part}.tsv'):
        n=int(r['canvas']);line=int(r['line'])
        fields='right_edge right history middle grammar left left_edge'.split()
        assert len(pages[n])==line-1
        v=[norm(r[k])for k in fields]
        full=''.join(v)
        assert len(full)>=25
        spans=[]
        for k,side in enumerate(SIDES):
            y=2+2*k;start=sum(map(len,v[:y]));stop=start+len(v[y])
            other=older[n,line][k]if part=='pilot'else norm(r['other_'+side])
            spans.append((start,stop,other))
        pages[n].append(full);key[n].append(spans)
    for n,lines in pages.items():
        assert len(lines)==17
        for side in (0,1):
            comps=[(s[a:b],t) for s,k in zip(lines,key[n]) for a,b,t in (k[side],)]
            a,b=map(''.join,zip(*comps))
            checks.append(dict(canvas=n,side=SIDES[side],lines=len(comps),
                 full_reading_letters=len(a),other_reading_letters=len(b),
                 exact_fragments=sum(x==y for x,y in comps),blanks=sum(not x for x,y in comps),
                 edit=edit(a,b),agreement=round(1-edit(a,b)/max(len(a),len(b)),5),
                 unmarked=sha256(chr(10).join(lines).encode()).hexdigest()))
    assert list(pages)==([31,32]if part=='pilot'else [51,71,91,111,131,141])
    return pages,key,checks

def orders(nonce):
    """Both strip readers use the same shuffled pages. Row zero is observed."""
    u=np.random.default_rng(153917+nonce)
    base=np.tile(np.arange(17),(N+1,1))
    full=base.copy()
    full[1:]=u.permuted(full[1:],axis=1)
    small=base.copy()
    for a,b in [(0,4),(4,8),(8,12),(12,17)]:small[1:,a:b]=u.permuted(small[1:,a:b],axis=1)
    q=np.concatenate((full,small[1:]))
    assert np.all(np.sort(q,axis=1)==np.arange(17))
    return q

def report(canvas,part,model,side,lines,spans,pred):
    assert len(pred)==len(lines)==len(spans)==17
    exact=meet=target=selected=0
    cand='';answer='';other='';where=[];joins=0
    for i,(line,s,(c,d)) in enumerate(zip(lines,spans,pred)):
        a,b,t=s[side]
        assert 0<=c<d<=len(line)
        exact+=int((a,b)==(c,d))
        meet+=max(0,min(b,d)-max(a,c))
        target+=b-a;selected+=d-c
        cand+=line[c:d]
        answer+=line[a:b]
        other+=t
        if i:joins+=int(line[c]==line[a:a+1] and good)
        good=line[d-1]==line[max(0,b-1):b]
        where.append(f'{c+1}-{d}')
    return dict(phase=part,canvas=canvas,side=SIDES[side],model=model,exact=exact,overlap=meet,
                target=target,selected=selected,f1=round(2*meet/(target+selected),5),two_letters=joins,
                edit=edit(answer,cand),other_edit=edit(other,cand),
                reference=answer,selected_string=cand,sites=' '.join(where))

if __name__=='__main__':
    for x in sys.argv[1:]or ['pilot']:
        w,k,z=material(x)
        print(x,len(w),'pages',sum(s['exact_fragments']for s in z),'agreed',
              sum(s['lines']for s in z),'letters',sum(s['full_reading_letters']for s in z))
