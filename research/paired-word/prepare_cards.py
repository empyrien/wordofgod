"""Keep the four original decks, concealing sources with fresh local numbers."""
from pathlib import Path
import hashlib,csv,sys
HERE=Path(__file__).resolve().parent


def read(path,first,last):
    with path.open() as f:
        return {(r['deck'],r['card']):[r['w'+str(i)] for i in range(first,last+1)] for r in csv.DictReader(f,delimiter='\t')}


def deal(src,dest,stage):
    assert stage in ('1','2')
    text=read(src/'private/cards.tsv',1,16)
    if stage=='2':
        tail=read(src/'private/endings.tsv',17,24)
        for k in text:
            text[k]+=tail[k]
    assert len(text)==96
    dest.mkdir()
    with (dest/'ids.csv').open('x') as f:
        print('deck,id,card,sha256',file=f)
        for deck in '1234':
            for tag in 'ab':
                name='d'+deck+tag
                root=dest/name
                root.mkdir()
                (root/'read.txt').write_bytes((HERE/('stage'+stage+'.txt')).read_bytes())
                sequence=sorted((j for d,j in text if d==deck),key=lambda j:hashlib.sha256(('parts/'+stage+'/'+name+'/'+j).encode()).digest())
                assert len(sequence)==24
                with (root/'cards.txt').open('w') as g:
                    for n,j in enumerate(sequence,1):
                        t=' '.join(str(i)+')'+w for i,w in enumerate(text[deck,j],1))
                        print(n,t,file=g)
                        print(name,n,j,hashlib.sha256(t.encode()).hexdigest(),file=f,sep=',')


if __name__=='__main__':
    deal(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3])
