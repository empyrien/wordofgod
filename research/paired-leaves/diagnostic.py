"""Replay the dynamic word-pair evidence, without the five-term display cap."""
from collections import Counter
from pathlib import Path
import csv, json, math, sys
import test as t


def signs(scores):
    return {'wins':sum(v>0 for v in scores),'losses':sum(v<0 for v in scores),
            'ties':scores.count(0)}


def run(raw,out):
    pin='BB00016'
    work=t.WORKS[pin]
    raw_rows=t.s.load(raw/'forms.tsv',{pin})[0]
    rows,skipped=t.read_rows(work,raw_rows[pin])
    units=t.pair_up({pin:rows},work['span'])
    old=t.judge(units,{pin:rows},'next')[0]
    saved=Path(__file__).resolve().parent/'masked'/'units.csv'
    with saved.open() as f:
        a=[r for r in csv.DictReader(f) if r['group']=='summary']
    assert old==[float(r['next']) for r in a]
    assert len(rows)==361 and len(units)==171
    past={pin:[]}
    def omit(terms,left=(),right=()):
        return round(math.fsum(x for x,u,v in terms if u not in left and v not in right),9)
    pairs=Counter()
    data=[]
    outcomes={}
    for slot,unit in enumerate(units,1):
        [(p,i,j)]=unit
        group=1+(i-47)//20
        assert i+1==j and (j-47)//20==group-1
        terms=t.weigh(*t.arrangements(rows,i,j,'next'),past)
        assert omit(terms)==old[slot-1]
        pairs.update((u,v) for x,u,v in terms)
        results=dict(all_terms=omit(terms),
                     omit_za=omit(terms,right=['ذا']),
                     omit_za_zi=omit(terms,right=['ذا','ذي']),
                     omit_inna=omit(terms,left=['ان','انه']),
                     omit_waw=omit(terms,left=['و']),
                     omit_three=omit(terms,left=['ان','انه','و']))
        data.append(dict(unit=slot,group=group,first=i,second=j,**results))
        for k,s in results.items():
            outcomes.setdefault(k,[]).append(s)
        for h in [i,j]:
            past[pin]+=t.lessons(rows,h,'next')
    groups={g:signs([r['all_terms'] for r in data if r['group']==g]) for g in range(1,20)}
    all_scores={k:signs(v) for k,v in outcomes.items()}
    counts={'contributions':{' '.join(k):v for k,v in sorted(pairs.items())},
            'scores':all_scores,'groups':groups,
            'group_votes':signs([g['wins']-g['losses'] for g in groups.values()])}
    print(counts['contributions'],all_scores,counts['group_votes'])
    detail=[]
    for i,row in rows.items():
        detail.append(dict(paragraph=i,group=1+(i-47)//20,slot=1+(i-47)%20,
                           has_za=int('ذا' in row.first),has_zi=int('ذي' in row.first),
                           has_an=int('ان' in row.second),has_anna_hu=int('انه' in row.second),
                           has_waw=int('و' in row.second)))
    out.mkdir()
    for fname,a in [('by_row',detail),('by_unit',data)]:
        with (out/(fname+'.csv')).open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=a[0],lineterminator='\n')
            w.writeheader()
            w.writerows(a)
    (out/'counts.json').write_text(json.dumps(counts,ensure_ascii=False,indent=2)+'\n')


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
