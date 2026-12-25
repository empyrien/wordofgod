"""Make two re-numbered reviews per stage. Reserved material is not read."""
from pathlib import Path
import csv, hashlib, sys
from collections import defaultdict

HERE=Path(__file__).resolve().parent

def h(s):
    return hashlib.sha256(s.encode()).hexdigest()

def deal(data,out,phase):
    assert phase in ['open','cont']
    with (data/'private'/('review_'+phase+'.tsv')).open() as f:
        source={r['card_id']:r['text'] for r in csv.DictReader(f,delimiter='\t')}
    assert len(source)==72
    arms=defaultdict(list)
    with (data/'arms.csv').open() as f:
        for r in csv.DictReader(f):
            if r['batch']=='primary':
                arms[r['item']].append(r['card_id'])
    assert len(arms)==24 and all(len(v)==3 for v in arms.values())
    n=12 if phase=='open' else 18
    words=(HERE/('first.txt' if phase=='open' else 'batch-end.txt')).read_text()
    out.mkdir(parents=True)
    k=[]
    for x in 'ab':
        chosen=sorted(arms,key=lambda i:h('sample/'+phase+'/'+x+'/'+i))
        for i in range(6):
            p=out/('d'+str(i+1)+x)
            p.mkdir()
            (p/'read.txt').write_text(words)
            ids=[sorted(arms[m],key=lambda c:h('slot/'+phase+'/'+x+'/'+c))[i%3] for m in chosen[(i//3)*12:(i//3+1)*12]]
            with (p/'cards.txt').open('x') as f:
                for num,j in enumerate(sorted(ids,key=lambda c:h('mix/'+phase+'/'+x+'/'+c)),1):
                    assert len(source[j].split())==n
                    print(num,source[j],file=f)
                    k.append([p.name,num,j,h(source[j])])
        assert sorted(r[2] for r in k if r[0][-1]==x)==sorted(source)
    with (out/'ids.csv').open('x',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['deck','id','card_id','sha256'])
        w.writerows(k)

if __name__=='__main__':
    deal(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
