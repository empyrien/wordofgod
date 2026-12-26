"""Compare the seven restored readings with three different controls and a rival list.
python3 -B sixth.py RAW OUTPUT
"""
from pathlib import Path
import sys
from positions import full,fold,HERE,MASTER,read,write,raw_text,PIN

# Specified before reading the numbered copy.
CALLS='صريخا امينا رئيفا عطيفا كوينا بيينا لقينا'.split()
REGION=range(6,13)


def main(raw,out):
    base,extra,link,p,rec=full(raw_text(raw,PIN))
    ref={int(z['row']):z['closing_3'] for z in read(MASTER)}
    actual={int(z['gate']):fold(z['word']).removesuffix('ا') for z in read(HERE/'list/D.csv')}
    results=[]
    for k,t in zip(REGION,CALLS):
        i=k+95
        a=actual[k]
        b=fold(t).removesuffix('ا')
        assert b==rec[i] and i in extra
        r=dict(gate=k,entry=i,match=int(b==a),earlier=int(b==actual[k-1]),
               later=int(b==actual[k+1]),reverse=int(b==actual[18-k]),
               unrepaired=int(a==base[i]),summary=int(a==fold(ref[i])))
        results.append(r)
    out.mkdir(exist_ok=True,parents=True)
    write(out/'sixth.csv',' '.join(results[0]),results)
    print({k:sum(r[k] for r in results) for k in list(results[0])[2:]})
    assert actual.keys()==set(range(5,14))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
