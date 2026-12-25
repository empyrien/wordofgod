"""Deal without revealing another version of the same sample to a reader."""
import csv,hashlib,sys
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def run(src,dest):
    with (src/'private/review.tsv').open() as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    assert len(rows)==48 and len({(r['item'],r['slot']) for r in rows})==48
    for phase in ['first','later']:
        code=[]
        for i in range(1,5):
            part=[r for r in rows if int(r['slot'])==i]
            assert len(part)==len(set(r['item'] for r in part))==12
            for tag in 'ab':
                deck='d'+str(i)+tag
                p=dest/phase/deck
                p.mkdir(parents=True)
                (p/'read.txt').write_text((HERE/(phase+'.txt')).read_text())
                data=''
                for n,r in enumerate(sorted(part,key=lambda t:sha('whole/'+phase+'/'+deck+'/'+t['item'])),1):
                    text=r['opening']+(' '+r['cont1'] if phase=='later' else '')
                    assert len(text.split())==(18 if phase=='later' else 12)
                    code.append([deck,n,r['item'],i,sha(text)])
                    data+=str(n)+' '+text+'\n'
                (p/'cards.txt').write_text(data)
        with (dest/phase/'ids.csv').open('x',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['deck','id','item','slot','sha256'])
            w.writerows(code)


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
