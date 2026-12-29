"""Keep letter headings fixed when comparing recurring passages.
python3 -B asr.py RAW FURTHER_DOCS NEW_OUT
"""
from pathlib import Path
from hashlib import sha256
import csv
import sys
from forecast import U,read,HERE
from scan import typed_words


def distance(p,q):
    row=list(range(len(q)+1))
    for i,x in enumerate(p,1):
        prev,row=row,[i]
        for j,y in enumerate(q,1):
            row.append(min(prev[j]+1,row[-1]+1,prev[j-1]+(x!=y)))
    return row[-1]


def positions(w):
    def label(name):
        key=['ثم','من','الحرف',name]
        if name!='السبعين':key+=['و','الستين']
        pp=[j for j,t in enumerate(w) if t=='ثم' and w[j:j+len(key)]==key]
        assert len(pp)==1,(name,pp)
        i=pp[0]+len(key)
        return pp[0],w[i+(w[i]=='حرف')]
    r=[label(n) for n in ['السابع','الثامن','التاسع','السبعين']]
    starts=[j for j,_ in r]
    assert [t for j,t in r]==['الالف','الباء','الالف','اللام'] and starts==sorted(starts)
    return starts


def pieces(w,start,end):
    for j in range(start+1,end):
        if w[j]=='الغفور' and w[j-1].endswith('المنان'):
            a=max(n for n in range(start,j) if w[n:n+3]==['في','عين','الكثرة'])
            assert 'التوحيد' in w[a:j] and 'العبد' in w[a:j]
            yield a,j+1


def main(raw,docs,out):
    data=next(t for p,t in read(raw) if p=='BB00010')
    ns=[int(n) for line in (raw/'forms.tsv').open() if line.startswith('BB00010\t')
        for _,n,*a in [line.split()] for x in a if U.letters(x)]
    assert len(ns)==len(data)
    records=[('PI',data,ns)]
    lib={int(r['volume']):r for r in csv.DictReader((HERE/'catalogue25f.tsv').open(),delimiter='\t')}
    for n in [14,40,69]:
        f=docs/lib[n]['name']
        assert sha256(f.read_bytes()).hexdigest()==lib[n]['sha256']
        words=typed_words(f.with_suffix('.docx'))
        records.append((str(n),[w for w,j,k in words],[j for w,j,k in words]))
    heads,phrases,repeats,scores,contexts=[],[],[],[],[]
    for name,w,pages in records:
        starts=positions(w)
        a,b,c,d=starts
        for i,j in enumerate(starts):
            heads.append([name,i+67,('alif','ba','alif','lam')[i],j,pages[j],starts[i+1]-j if i<3 else ''])
        zones=[j for j in range(b+1,c-1) if w[j-1] in ('بر','بير') and w[j] in ('ارض','الارض')]
        assert len(zones)==5,(name,zones)
        for i,j in enumerate(zones):
            phrases.append([name,i+1,j-1,pages[j-1],w[j-1],w[j+1]])
        common=list(pieces(w,a,b))+list(pieces(w,b,c))
        for j,end in common:
            segment=w[j:end]
            key=next((q for q in ('المفقود','المقصود') if q in segment),'')
            letter=67+(j>=b)
            repeats.append([name,letter,j,end,pages[j],pages[end-1],end-j,len(''.join(segment)),key])
            contexts.append((name,letter,''.join(segment)))
            if letter==68:assert zones[-2]<j<end<=zones[-1]
        if len(common)==2:
            (t1,x1),(t2,x2)=common
            r1,r2=''.join(w[t1:x1]),''.join(w[t2:x2])
            scores.append([name,len(r1),len(r2),distance(r1,r2),x2-x1,t2-t1])
        else:assert len(common)==1 and b<=common[0][0]<c
    pairs=[[a,b,c,d,distance(p,q)] for i,(a,b,p) in enumerate(contexts)
           for c,d,q in contexts[i+1:]]
    out.mkdir()
    U.write(out,'headings.csv','source number name word page_or_paragraph to_next',heads)
    U.write(out,'phrases.csv','source sequence word page_or_paragraph form following',phrases)
    U.write(out,'recurrence.csv','source heading start stop page_or_paragraph last words letters variant',repeats)
    U.write(out,'within.csv','source letters67 letters68 edits between_ends between_starts',scores)
    U.write(out,'distances.csv','first heading second other_heading edits',pairs)
    print(scores)


if __name__=='__main__':
    main(*(Path(a) for a in sys.argv[1:]))
