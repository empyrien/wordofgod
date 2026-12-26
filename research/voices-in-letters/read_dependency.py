"""Match each independently shuffled answer to its true order.
python3 -B read_dependency.py DATA [PRIVATE_FOLDER]
Answer explanations are never needed for numerical reproduction.
"""
from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from math import comb
import json,sys
from dependency import read,write,ABC

GROUPS=('control','main','extra','follow')


def extract(keys,private):
    assert len(keys)==198
    for r in keys:
        n=int(r['item'])
        if r['reader']=='Claude':
            root=private/f'dread{n:03d}'
            prompt=root/'task.txt'
            a=json.loads((root/'review.json').read_text())
            assert not a['is_error']
            content=a['result'].strip()
        else:
            folder=private/('discourse%02d'%int(r['batch']))
            prompt=folder/('%03d.txt'%n)
            content=(folder/('%03d.ans'%n)).read_text().strip()
        assert sha256(prompt.read_bytes()).hexdigest()==r['digest']
        lines=content.splitlines()
        guess,mark=lines[0].split()
        assert ''.join(sorted(guess))==ABC and mark in ('ONE','FREE','KNOWN')
        yield dict(reader=r['reader'],item=n,answer=guess,mark=mark,
              lines=len(lines),sha256=sha256(content.encode()).hexdigest())


def score(given,truth):
    # truth names the shuffled block to read in each position.
    p=[truth.index(t)+1 for t in given]
    v=sum(a>b for k,a in enumerate(p) for b in p[k+1:])
    return dict(sequence=''.join(map(str,p)),inversions=v,
           adjacencies=sum(b==a+1 for a,b in zip(p,p[1:])),orientation='forward' if v<=1 else 'backward')


def upper(n,k):
    return sum(comb(n,j)*5**(n-j) for j in range(k,n+1))/6**n


def run(out,private=None):
    assert score('BAC','BCA')['sequence']=='132'
    assert score('ACB','BCA')['inversions']==3 and score('ABC','CAB')['adjacencies']==1
    keys=read(out/'dependency-key.csv')
    path=out/'dependency-replies.csv'
    if private:
        r=list(extract(keys,private))
        write(path,' '.join(r[0]),r)
    answers={(r['reader'],r['item']):r for r in read(path)}
    assert len(answers)==len(keys)==198
    stats=[]
    items=defaultdict(dict)
    counts=[]
    for r in keys:
        u=r['reader']
        a=answers[u,r['item']]
        expected=r['order']
        rank=score(a['answer'],expected)
        mark=a['mark']
        good=mark!='KNOWN' and rank['inversions']==0
        assert rank['inversions']!=0 or rank['adjacencies']==2
        item=dict(case=r['case'],work=r['work'],group=r['group'],follow=r['follow'],reader=u,
                item=r['item'],mark=mark,**rank,correct=int(good),both_links=int(good and mark=='ONE'))
        stats.append(item)
        items[int(r['case'])][u]=item
    for u in ['Claude','Codex']:
        for group in GROUPS:
            rows=[r for r in stats if r['reader']==u and (r['group']==group or
                      (group=='follow' and r['follow']=='1'))]
            n=len(rows)
            k=sum(x['correct'] for x in rows)
            ranks=Counter(x['inversions'] for x in rows)
            mark=Counter(x['mark'] for x in rows)
            same=sum(x['both_links'] for x in rows)
            test=upper(n,k) if group=='main' else None
            counts.append(dict(reader=u,group=group,n=n,correct=k,ONE=mark['ONE'],
                ONE_right=same,ONE_wrong=mark['ONE']-same,known=mark['KNOWN'],
                single_join=sum(x['adjacencies']==1 for x in rows),
                first_before_last=ranks[0]+ranks[1],reverse_tendency=ranks[2]+ranks[3],
                **{'inv'+str(i):ranks[i] for i in range(4)},
                probability='' if test is None else format(test,'.9g'),
                adjusted='' if test is None else format(min(1,test*2),'.9g')))
    joint=[]
    for case,d in sorted(items.items()):
        c,x=d['Claude'],d['Codex']
        assert (c['work'],c['group'],c['follow'])==(x['work'],x['group'],x['follow'])
        joint.append(dict(case=case,work=c['work'],group=c['group'],follow=c['follow'],
                   Claude=c['item'],Codex=x['item'],order1=c['sequence'],order2=x['sequence'],
                   verdict1=c['mark'],verdict2=x['mark'],same=int(c['sequence']==x['sequence']),
                   correct=c['correct']*x['correct'],both=c['both_links']*x['both_links']))
    assert len(joint)==99
    for label,data in [('scored',stats),('counts',counts),('joint',joint)]:
        write(out/('dependency-'+label+'.csv'),' '.join(data[0]),data)
    for r in counts:print(*r.values())
    for group in GROUPS:
        rows=[r for r in joint if r['group']==group or (group=='follow' and r['follow']=='1')]
        print(group,len(rows),*(sum(x[k] for x in rows) for k in ('same','correct','both')))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
