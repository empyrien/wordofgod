"""Assign the two panels to separate readers. Keep the first four pairs fixed."""
import csv
import sys
from pathlib import Path
from hashlib import sha256

def h(s):
    return sha256(s.encode()).hexdigest()

def run(src,dst,stage):
    def read(name):
        return {r['card']:r for r in csv.DictReader((src/'private'/(name+'.tsv')).open(),delimiter='\t')}
    opening=read('openings')
    assert stage in ('first','later')
    if stage=='later':tail=read('continuations')
    dst.mkdir()
    with (dst/'ids.csv').open('x') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['deck','id','card','sha256'])
        for k in ('1','2'):
            cards=[c for c,r in opening.items() if r['packet']==k]
            for tag in ('a','b'):
                key='d'+k+tag
                folder=dst/key
                folder.mkdir()
                (folder/'read.txt').write_bytes(Path(__file__).with_name(stage+'.txt').read_bytes())
                with (folder/'cards.txt').open('x') as g:
                    for j,c in enumerate(sorted(cards,key=lambda v:h(stage+'/'+key+'/'+v)),1):
                        s=opening[c]['words']
                        assert len(s.split())==8
                        if stage=='later':
                            s+=' '+tail[c]['next_words']
                            assert len(s.split())==12
                        writer.writerow([key,j,c,h(s)])
                        print(j,s,file=g)

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
