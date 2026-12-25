"""Join the sealed independent readings without reading the next words."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
from screen import HERE,dump,read,ints


def judge(name):
    key=read(HERE/(name+'-key.csv'))
    folder=HERE/(name+'-answers')
    ids=defaultdict(list)
    for r in key:
        ids[r['deck']].append(r['card'])
    answers={}
    for deck in sorted(ids):
        for arm in ['first','second']:
            reader='sol' if arm=='second' else 'claude'
            f=folder/(deck+'-'+reader+'.psv')
            if arm=='first' and not f.is_file():
                f=folder/(deck+'-alternate.psv')
                reader='alternate'
            seen=[]
            for s in f.read_text().splitlines():
                if not s.strip() or s.startswith(chr(96)):
                    continue
                card,mark,begin,reason=[a.strip() for a in s.split('|')]
                assert mark in ('Y','U','N') and reason and card not in seen
                assert int(begin) in ([0] if mark=='N' else [1,2,3,4,5]),(card,begin)
                answers[card,arm]=(reader,mark,int(begin),reason)
                seen.append(card)
            assert seen==sorted(set(ids[deck])),(deck,arm)
    return key,answers


def tally(name,out):
    key,ans=judge(name)
    out.mkdir()
    stats=defaultdict(Counter)
    retain=defaultdict(set)
    pairs=defaultdict(dict)
    rows=[]
    flags={r['route'] for r in read(HERE/'counts/votes.csv') if
           r['arm'] in ('order','rival') and r['vote']=='Y'}
    for r in key:
        c,t,arm,panel=r['card'],r['route'],r['arm'],r['panel']
        a,m,b,_=ans[c,'first']
        d,n,e,_=ans[c,'second']
        ps=ints(r['global_one_based'])
        span=ps[4:12]
        jumps=sum(y-x>1 for x,y in zip(span,span[1:]))
        if arm in ('order','rival'):
            assert jumps>=2
        extra=sum(y-x>1 for x,y in zip(ps[11:],ps[12:]))
        clear=m==n=='Y'
        loose='N' not in (m,n)
        if name!='second' and arm in ('order','rival'):
            clear=clear and extra>=2
        z=stats[panel,arm]
        z['n']+=1
        z['both_y']+=clear
        z['both_positive']+=loose
        z['any_y']+='Y' in (m,n)
        z['any_positive']+=(m,n)!=('N','N')
        rows.append([t,panel,arm,c,a,m,b,d,n,e,jumps,extra,int(clear)])
        if arm in ('order','rival'):
            pairs[t][arm]=m+n
            if clear:
                retain[t].add('clear')
            if loose:
                retain[t].add('both_at_least_U')
            if 'Y' in (m,n):
                retain[t].add('any_Y')
            if t in flags:
                retain[t].add('initial_Y')
    dump(out/'tally.csv','panel arm n both_y both_positive any_y any_positive',
         ([panel,arm,*[z[k] for k in ['n','both_y','both_positive','any_y','any_positive']]]
          for (panel,arm),z in sorted(stats.items())))
    dump(out/'judgments.csv','route panel arm card reader1 vote1 start1 reader2 vote2 start2 jumps extra clear',rows)
    dump(out/'pairs.csv','route order rival basis',
         ([t,p['order'],p['rival'],' '.join(sorted(retain.get(t,set())))] for t,p in sorted(pairs.items())))
    print('flagged for inspection',len(retain),sorted(retain))


if __name__=='__main__':
    tally(sys.argv[1],Path(sys.argv[2]))
