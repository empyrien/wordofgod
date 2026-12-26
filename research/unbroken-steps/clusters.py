"""Sensitivity to shared families, repeated paths and reader choice.

All statistics are descriptive. The sign flips are diagnostics under the
specified exchangeability assumptions, not a model of textual composition.
"""
from collections import Counter, defaultdict
import json
from math import comb
from pathlib import Path
from screen import read,dump,sites,HERE,h
from tally import extract
import sys


def check_groups(data,marks,field):
    groups=defaultdict(Counter)
    for key,r in data.items():
        c=groups[field(r)]
        a,b=marks[key,'order'],marks[key,'rival']
        c['n']+=1
        c['first']+=a
        c['other']+=b
        c['delta']+=a-b
    obs=sum(r['delta'] for r in groups.values())
    dist=Counter({0:1})
    for v in groups.values():
        d=v['delta']
        if d:
            nxt=Counter()
            for k,c in dist.items():
                nxt[k+d]+=c
                nxt[k-d]+=c
            dist=nxt
    den=sum(dist.values())
    return {'groups':len(groups),'non_tied_groups':sum(v['delta']!=0 for v in groups.values()),
            'order_minus_rival':obs,'largest':max(v['n'] for v in groups.values()),
            'p_two_sided_if_exchangeable':sum(c for k,c in dist.items() if abs(k)>=abs(obs))/den,
            'leave_one_out':[min(obs-v['delta'] for v in groups.values()),
                             max(obs-v['delta'] for v in groups.values())]},groups


def main(out):
    data={r['id']:r for r in sites()}
    marks={(r['route'],r['arm']):int(r['vote'] in ('U','Y')) for r in read(HERE/'counts/votes.csv')}
    out.mkdir()
    overall={}
    for name,field in [('supply',lambda r:r['family']),('destination',lambda r:r['target']),
                       ('paragraph',lambda r:r['target']+'-'+r['paragraph']),
                       ('first_twelve',lambda r:' '.join(r['steps'].split()[:12])),
                       ('site',lambda r:r['id'])]:
        result,groups=check_groups(data,marks,field)
        overall[name]=result
        if name in ('supply','destination','first_twelve'):
            dump(out/(name+'.csv'),'group n original rival original_minus_rival',
                 ([k,v['n'],v['first'],v['other'],v['delta']] for k,v in sorted(groups.items(),key=lambda pair:(-pair[1]['n'],pair[0]))))
    roles=defaultdict(list)
    for r in read(HERE/'counts/votes.csv'):
        roles[r['card']].append(r['arm'])
    by=defaultdict(Counter)
    packets=[]
    for f in sorted((HERE/'calibration').glob('*.psv')):
        x=extract(HERE/'answers'/f.name)
        y=extract(f,list(x))
        packets.append(f.stem)
        for i in x:
            s=''.join('1' if z[i][0] in ('Y','U') else '0' for z in (x,y))
            by['distinct'][s]+=1
            for arm in roles[i]:
                by[arm][s]+=1
    assert len(packets)==3 and sum(by['distinct'].values())==480
    overall['same_card']={'packets':packets,'counts':by,'code':'First digit Claude, second Sol. 1 for Y or U through word twelve.'}
    (out/'groups.json').write_text(json.dumps(overall,indent=2,sort_keys=True)+'\n')
    tagged=read(HERE/'second-scores/judgments.csv')
    leads=[r for r in tagged if (r['panel'],r['arm']) in [('screen','order'),('screen','rival')]
           and (r['arm']=='order' and 'N' not in r['vote1']+r['vote2'] or r['arm']=='rival' and int(r['clear']))]
    assert len(leads)==10
    by={(r['route'],r['arm']):r for r in read(HERE/'second-key.csv')}
    extended={(r['route'],r['arm']):r for r in read(HERE/'extend-key.csv')}
    rows=[]
    for r in leads:
        k,arm=r['route'],r['arm']
        x=data[k]
        p=list(map(int,extended[k,arm]['global_one_based'].split()))
        steps=[b-a for a,b in zip([int(x['base'])]+p,p)]
        assert p[:12]==list(map(int,by[k,arm]['global_one_based'].split()))
        rows.append([k,arm,x['source'],x['source_paragraph'],x['word'],x['target'],x['paragraph'],
                     r['card'],r['vote1']+r['vote2'],extended[k,arm]['card'],' '.join(map(str,steps))])
    dump(out/'closest.csv','route arm source para word destination start second_card marks follow_card actual_steps',rows)


if __name__=='__main__':
    main(Path(sys.argv[1]))
