"""Compare two implementations on every work and all three four-item windows."""
import sys,csv
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
from claude_praises import windows
from four_praises import PANEL, RUNS, records, alphabet, save

def main(raw,out):
    _,v=alphabet(raw)
    counter=Counter()
    checks=defaultdict(list)
    for p,f,l,b,w in records(raw,PANEL):
        if not w:continue
        t=[v[i]for i in w]
        assert b[-1]==len(t)
        q=[t[i:j]for i,j in zip([0]+b,b)]
        for kind in ('name','literal'):
            for run,gap,cross in RUNS:
                key=p[:2],kind,run
                counter[key]+=1
                for starts,order in windows(q,kind,gap,cross):
                    checks[key].append((p,tuple(i+1 for i in starts),order))
    wanted=defaultdict(list)
    with (out/'four-windows.csv').open()as fs:
        for r in csv.DictReader(fs):
            if r['size']!='4':continue
            key=r['panel'],r['kind'],r['run']
            wanted[key].append((r['work'],tuple(int(z.split('.')[1])for z in r['sites'].split()),r['order']))
    verify=[]
    for key,n in sorted(counter.items()):
        a,b=checks[key],wanted[key]
        same=Counter(a)&Counter(b)
        for u,y in [('claude',Counter(a)-same),('direct',Counter(b)-same)]:
            if y:print(key,u,y)
        verify.append(dict(panel=key[0],kind=key[1],run=key[2],works=n,direct=len(b),claude=len(a),
                match=same.total(),sha256=sha256(repr(sorted(a)).encode()).hexdigest()))
    save(out/'four-check.csv',verify)
    print('work x settings',counter.total(),'coincident',sum(z['match']for z in verify),
           'direct',sum(z['direct']for z in verify),'Claude',sum(z['claude']for z in verify))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
