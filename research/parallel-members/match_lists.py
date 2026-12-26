"""Use only the original inventory, in fixed source order.
python3 -B match_lists.py RAW OUTPUT
"""
from pathlib import Path
import json,csv,sys
from collections import Counter
from crosswise import run,held
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'nineteen-rivers'))
from test_roles import primary


def source(raw,author,counts):
    for h,f,l,ps in primary(raw):
        if h[:2]==author:
            counts[author]['works']+=1
            counts[author]['words']+=sum(len(w) for _,w in ps)
            yield h,f,l,ps


def study(raw,out):
    counts={h:Counter() for h in ('BB','BH','AB')}
    verdict,actual,split,names=run({k:source(raw,k,counts) for k in counts})
    print(counts,len(names))
    print([(h,r,s['real']['fams'],s['planted']['fams']) for h,(r,s) in verdict.items()])
    (out/'cross.json').write_text(json.dumps({'counts':counts,'types':len(names),
        'studies':verdict},sort_keys=True,indent=2)+'\n')
    with (out/'cross.csv').open('w') as stream:
        c=csv.writer(stream,lineterminator='\n')
        c.writerow('kind study family work language paragraph a b pairs left right later lead best'.split())
        for typ,rows in [('real',actual),('split',split)]:
            for f in rows:
                h,l,p,a,b=f['ref']
                t=f['T']
                c.writerow([typ,int(held(f['fam'])),f['fam'],h,l,p,a+1,b+1,len(t),
                    len(f['A'][0]),len(f['B'][0]),len(f['more'][0]),
                    format(t[0]-sum(t)/len(t),'.9g'),int(t[0]>max(t[1:]))])


if __name__=='__main__':study(*map(Path,sys.argv[1:]))
