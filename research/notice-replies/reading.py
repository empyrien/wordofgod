"""Prepare and evaluate the twenty anonymized reading pairs. See reading-plan.md.
Only the seed, source hashes, mask indices, assignments and aggregate counts may be shared.
"""
import csv
from collections import defaultdict
from math import comb
from pathlib import Path
from fractions import Fraction
from random import Random
import hashlib,json,sys
from examples import HERE,U


def sha(text):return hashlib.sha256(text.encode()).hexdigest()


def inputs(raw):
    trials=[r for r in csv.DictReader((HERE/'cases/inclusions.csv').open())
            if r['panel']=='extension' and r['decision']=='kept']
    assert len(trials)==40
    need={r[k] for r in trials for k in ['block','report']}
    allwords=defaultdict(list)
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] not in need:continue
        p,n,*w=line.split()
        allwords[p].extend(w)
    result={}
    for r in trials:
        a=int(r['left'])
        h,p=r['report'],r['block']
        key=sha('panel26|'+h+'|'+p+'|'+r['start'])
        result[key]=[allwords[h][a-60:a],allwords[p][:60]]
    assert len(result)==40 and all(len(w)==60 for z in result.values() for w in z)
    return result


def label(key,j):
    return sha('mask26|'+str(j)+'|'+key)[:8]


def phrases(examples):
    rows={label(k,j):(k,j,v[j]) for k,v in examples.items() for j in [0,1]}
    assert len(rows)==80
    return dict(sorted(rows.items()))


def blind_files(raw,directory):
    examples=inputs(raw)
    rows=phrases(examples)
    directory.mkdir()
    for j in range(2):
        with (directory/('fragments'+str(j)+'.txt')).open('x') as f:
            for code,(k,i,w) in rows.items():
                if j!=i:continue
                print(code,file=f)
                for lo in range(0,60,10):
                    print('  '.join(str(n+1)+'='+s for n,s in enumerate(w[lo:lo+10],lo)),file=f)
                print(file=f)
    import secrets
    seed=secrets.token_hex(32)
    (directory/'seed.txt').write_text(seed+'\n')
    (directory/'seed.sha256').write_text(sha(seed)+'\n')
    print('Commitment',sha(seed))


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    if sys.argv[1]=='blind':blind_files(Path(sys.argv[2]),Path(sys.argv[3]))
