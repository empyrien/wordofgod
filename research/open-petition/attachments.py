"""Label-free grammatical diagnostics from the frozen positions."""
import csv,hashlib,sys
from pathlib import Path

HERE=Path(__file__).resolve().parent


def make(raw,part,out):
    assert part in ('initial','reserved')
    with (HERE/part/'positions.csv').open(newline='') as f:
        rows=[(i,r) for i,r in enumerate(csv.DictReader(f),1) if
              r['form'] in ('carried','repeated') and r['author']=='BH'
              and 17<=int(r['words_between'])<=32]
    pins={r['pin'] for _,r in rows}
    words={}
    with (raw/'forms.tsv').open() as f:
        for line in f:
            if line.partition('\t')[0] in pins:
                pin,n,*w=line.rstrip('\n').split('\t')
                words[pin,n]=w
    cases=[]
    for i,r in rows:
        p=words[r['pin'],r['paragraph']]
        start=int(r['opening_word'])-1
        j=int(r['join_word'])-1
        assert j-start==int(r['words_between']) and start>=0
        loc=p[start:j]+['['+p[j]+']']+p[j+1:j+16]
        s=' '.join(loc)
        sha=hashlib.sha256(('syntax/'+s).encode()).hexdigest()
        cases.append((sha,i,s))
    out.mkdir()
    n=(len(cases)+17)//18
    held={}
    with (out/'key.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['index','row','deck','sha256'])
        for j,(sig,i,s) in enumerate(sorted(cases)):
            code=str(100000+(int(sig,16)%900000))
            deck='q%02d'%(1+j%n)
            assert code not in held
            held[code]=deck,s
            w.writerow([code,i,deck,sig])
    for deck in sorted(set(x for x,_ in held.values())):
        d=out/deck
        d.mkdir()
        (d/'cards.txt').write_text(''.join(f'{c} {s}\n' for c,(k,s) in held.items() if k==deck))
        (d/'read.txt').write_bytes((HERE/'attach.txt').read_bytes())
    print(len(rows),'cards',n,'decks')


if __name__=='__main__':
    make(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]))
