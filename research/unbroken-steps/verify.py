"""Recreate all three rounds and compare to the ballots committed at the time."""
from tempfile import TemporaryDirectory
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from bisect import bisect_left
import sys,gzip
import screen as S
import tally,second,extend,confirm,clusters,inscription

HERE=S.HERE


def same(folder,reference):
    assert {f.name for f in folder.iterdir()}=={f.name for f in reference.iterdir()},reference.name
    for f in folder.iterdir():
        assert f.read_bytes()==(reference/f.name).read_bytes(),f.name


def verify(raw,volumes,d):
    S.assemble(raw,d/'first')
    for name in ('totals.json','decks.csv'):
        assert (d/'first'/name).read_bytes()==(HERE/'routes'/name).read_bytes()
    assert (d/'first/lookup.csv').read_bytes()==gzip.decompress((HERE/'routes/lookup.csv.gz').read_bytes())
    tally.tally(d/'first',HERE/'answers',d/'counts',False)
    same(d/'counts',HERE/'counts')
    rows=S.sites()
    meta,forms=S.load(raw,rows)
    for k,generate,n in [('second',second.enumerate_arms,16),('extend',extend.next_six,8)]:
        second.deal(generate(rows,meta),forms,d/k,k+'.txt',n,k+'-v1')
        assert (d/k/'key.csv').read_bytes()==(HERE/(k+'-key.csv')).read_bytes(),k
        confirm.tally(k,d/(k+'-scores'))
        same(d/(k+'-scores'),HERE/(k+'-scores'))
    clusters.main(d/'groups')
    same(d/'groups',HERE/'groups')
    if volumes:
        inscription.check(raw,volumes,d/'inscription')
        same(d/'inscription',HERE/'inscription')


def show(raw,route):
    r=next(r for r in S.sites() if r['id']==route)
    meta,forms=S.load(raw,[r])
    a,b=S.replay(r,meta)
    words=forms[r['target']]
    _,ends,_=meta[r['target']]
    _,_,steps=meta[r['source']]
    print('Source',r['source'],'paragraph',r['source_paragraph'],'word',r['word'])
    print('Target',r['target'],'paragraph',r['paragraph'])
    print('No. Advance Offset Para Word Original | Other advance and word')
    for i,(p,q) in enumerate(zip(a,b)):
        para=bisect_left(ends,p)
        old=b[i-1] if i else int(r['base'])
        print(i+1,steps[int(r['start'])-1+i],p-int(r['base']),para,p-ends[para-1],words[p-1],
              '|',q-old,words[q-1])
        if i in (11,17):
            print('---')
    for label,indices in [('Original',a),('Rival',b)]:
        print(label,' | '.join(' '.join(words[p-1] for p in indices[i:j]) for i,j in [(0,12),(12,18)]))


if __name__=='__main__':
    if len(sys.argv)==4 and sys.argv[2]=='show':
        show(Path(sys.argv[1]),sys.argv[3])
    else:
        assert len(sys.argv) in (2,3),'python3 -B verify.py RAW [VOLUMES] or RAW show ROUTE'
        with TemporaryDirectory() as tmp,redirect_stdout(StringIO()):
            verify(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)==3 else None,Path(tmp))
        print('All three rounds and group tables agree.'+
              (' Edition check agrees.' if len(sys.argv)==3 else ' Edition check omitted.'))
