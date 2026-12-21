"""Hide one boundary. Apply the same cut rule to the eight irregular groups."""
from math import fsum
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
from order import study, train, features, HERE, EPS


def delta(bag, logp, j):
    a,b=logp[j:j+2]
    return [a.get(x,a[None])-b.get(x,b[None]) for _,x,*_ in bag]


def cut(bag,logp,j):
    d = delta(bag,logp,j)
    # The all-right log-likelihood is constant across cuts.
    scores = [fsum(d[:k]) for k in range(1,len(d))]
    spans = [k+1 for k,s in enumerate(scores) if abs(s-max(scores))<=EPS]
    return dict(paras=[r[0] for r in bag], letters=''.join(r[1] for r in bag),
                score_above_all_right=[round(s,12) for s in scores],
                cuts=spans, next_paragraph=[bag[k][0] for k in spans])


def summarize(log):
    valid = [r for r in log if len(r['paras'])>2]
    return dict(total=len(log), with_choice=len(valid),
                exact=sum(r['cuts']==[r['true']] for r in valid),
                ties=sum(len(r['cuts'])!=1 for r in valid),
                within_one=sum(len(r['cuts'])==1 and abs(r['cuts'][0]-r['true'])<=1 for r in valid),
                expect_uniform=fsum(1/(len(r['paras'])-1) for r in valid if len(r['cuts'])==1),
                halfway=sum(r['true']==len(r['paras'])//2 for r in valid))


def main(collection):
    five,names = study('five'),study('names')
    train_data = [[features(five,s) for s in d['sections'][:4]] for d in five.segment(five.load(collection))]
    logp=train(train_data,'end')[1]
    tests={'12':[],'34':[]}
    odd=[]
    for u in names.segment(names.load(collection)):
        sec=u['sections']
        pos=''.join(str(s['position']) for s in sec)
        bags=[features(names,s) for s in sec]
        if u['eligible'] and all(bags):
            for j,which in [(0,'12'),(2,'34')]:
                out=cut(bags[j]+bags[j+1],logp,j)
                tests[which].append(dict(marker=u['marker'], true=len(bags[j]), **out))
        elif pos in ('134','123','1233'):
            note=dict(marker=u['marker'], positions=pos, observed=[s['start'] for s in sec])
            if pos=='1233':
                vals=[delta(b,logp,2) for b in bags[2:]]
                means=[fsum(v)/len(v) if v else None for v in vals]
                note.update(paras=[[r[0] for r in b] for b in bags[2:]],
                            letters=[''.join(r[1] for r in b) for b in bags[2:]],
                            log_odds_3_over_4=means)
                if None not in means:
                    a,b=means
                    note.update(standalone=[3 if x>EPS else 4 if x<-EPS else 0 for x in means],
                                assignment='34' if a-b>EPS else '43' if b-a>EPS else 'tie')
            else:
                j=0 if pos=='134' else 2
                note.update(cut(bags[j],logp,j))
            odd.append(note)
    benchmarks={k:summarize(v) for k,v in tests.items()}
    print(benchmarks)
    for r in odd:
        print(r['marker'],r['positions'],r['observed'],r['letters'],
              r.get('next_paragraph',r.get('assignment')),r.get('standalone',''))
    result=dict(benchmarks=benchmarks,irregular=odd,known=tests)
    assert len(odd)==8 and all(len(v)==112 for v in tests.values())
    (HERE/'gaps.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))
