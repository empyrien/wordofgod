"""Recreate blind panels from the first transcriptions before harmonising spelling.
python3 -B vertical_read.py DIR_CONTAINING_VERTICAL_LETTERS_CSV OUT PRIVATE
"""
import csv,sys,random,re,hashlib
from pathlib import Path
from vertical import write

KEYS=('right','inside_right','inside_left','left')
SEED=271927


def letters(s):return ''.join(s.split()).replace('؟','?')


def edits(x,y):
    v=list(range(len(y)+1))
    for i,a in enumerate(x):
        z=[i+1]
        for j,b in enumerate(y):
            # Two unreadable letters do not support one another.
            z.append(min(v[j]+int(a!=b or a=='?'),v[j+1]+1,z[-1]+1))
        v=z
    return v[-1]


def form(src,out,private):
    rows=list(csv.DictReader((src/'vertical-letters.csv').open()))
    bank={(a,c):[r for r in rows if(r['reader'],r['leaf'])==(a,c)]for a in ('lead','reserve')for c in ('15a','15b')}
    for j,x in bank.items():
        assert [int(r['line'])for r in x]==list(range(1,18)),j
    def fetch(a,k):return [letters(row[k])for c in ('15a','15b')for row in bank[a,c]]
    scores=[];choices=[];questions=[];rng=random.Random(SEED)
    for k in KEYS:
        a=fetch('lead',k);b=fetch('reserve',k)
        for leaf,m,n in [('15a',0,17),('15b',17,34),('both',0,34)]:
            x=''.join(a[m:n]);y=''.join(b[m:n])
            cost=edits(x,y)
            scores.append(dict(col=k,leaf=leaf,units=n-m,exact_units=sum(u==v and '?'not in u for u,v in zip(a[m:n],b[m:n])),
                               lead_letters=len(x),other_letters=len(y),unknown_lead=x.count('?'),unknown_other=y.count('?'),
                               edits=cost,similarity=round(1-cost/max(len(x),len(y)),6)))
    for j,k in enumerate(KEYS[1:3]):
        t=fetch('lead',k)
        o=list(range(34));rev=list(reversed(o));swap=[i^1 for i in o]
        perm=o[:17];tail=o[17:];rng.shuffle(perm);rng.shuffle(tail)
        tests=[('top',o),('reverse',rev),('pairs',swap),('local',perm+tail)]
        random.Random(SEED+100+j).shuffle(tests)
        for code,(rule,idx)in zip(('ABCD','EFGH')[j],tests):
            s=''.join(t[i] for i in idx)
            r=dict(code=code,col=k,rule=rule,length=len(s),sha256=hashlib.sha256(s.encode()).hexdigest(),
                   order=' '.join(str(i+1)for i in idx),end_first_half=sum(len(t[i])for i in idx[:17]))
            choices.append(r)
            questions.append(code+'   '+s)
    write(out/'vertical-agreement.csv',scores)
    write(out/'vertical-key.csv',choices)
    (private/'vertical-deck.txt').write_text('\n'.join(questions)+'\n')
    for row in scores:
        if row['leaf']=='both':print(row)


if __name__=='__main__':form(*map(Path,sys.argv[1:]))
