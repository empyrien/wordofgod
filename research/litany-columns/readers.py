"""Score the two-part reading panel in read.md. No text or free comments released.
python3 -B readers.py KEY SCORES.csv OUT [--columns]
To regenerate scores locally, supply --collect FOLDER instead of an existing
SCORES.csv, with FOLDER/c25{ax,ay,bx,by}/{first,second}.psv. Six fields:
card|grade|literal|join|unresolved|recognised quotation with source. '-' = blank.
"""
import argparse
import csv
import json
import math
from pathlib import Path


def collect(base, scores):
    with scores.open('x',newline='',encoding='utf8') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(['card','reader','part','grade','both_fields','recognised'])
        for k in ['ax','ay','bx','by']:
            for n,title in enumerate(['first','second'],1):
                for line in (base/('c25'+k)/(title+'.psv')).read_text(encoding='utf8').splitlines():
                    label,g,literal,join,missing,reference = [x.strip() for x in line.split('|')]
                    assert label[0].lower() == k[0]
                    w.writerow([label,k[1],n,g or '0',int(all(x not in ('','-') for x in (literal,join))),
                                int(reference not in ('','-'))])


def rows(path,sep=','):
    with path.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f, delimiter=sep))


def score(key, scores, out, columns):
    deck = {x['card']:x for x in rows(key,'\t')}
    assert len(deck)==96
    votes = {}
    for r in rows(scores):
        code = r['card'], r['reader'], int(r['part'])
        grade = int(r['grade'])
        assert code not in votes and grade in range(4)
        if grade >= 2 and not int(r['both_fields']):
            grade = 1
        votes[code] = (grade, bool(int(r['recognised'])))
    assert len(votes)==384
    def result(card):
        v = [votes[card,reader,n] for reader in 'xy' for n in [1,2]]
        return min(g for g,_ in v)>=2, any(k for _,k in v)
    def count(version):
        c = [result(k) for k,d in deck.items() if d['arm']=='prose' and d['version']==version]
        assert len(c) == (24 if version=='source' else 12)
        used = [hit for hit,known in c if version!='source' or not known]
        return dict(eligible=len(used), connected=sum(used), excluded=len(c)-len(used))
    a,b,c = map(count, ['source','rearranged','spliced'])
    valid = a['eligible']>=16 and 4*a['connected']>=3*a['eligible'] and max(b['connected'],c['connected'])<=2
    report = dict(source=a,rearranged=b,spliced=c,gate='usable' if valid else 'TOO_WEAK')
    if columns and valid:
        pairs = {}
        for card,d in deck.items():
            if d['arm']!='column':
                continue
            pairs.setdefault(d['pin'],{})[d['version']] = result(card)[0]
        assert len(pairs)==24 and all(len(q)==2 for q in pairs.values())
        only = sorted(p for p,v in pairs.items() if v['source'] and not v['rearranged'])
        other = sorted(p for p,v in pairs.items() if not v['source'] and v['rearranged'])
        both = sum(all(v.values()) for v in pairs.values())
        n = len(only)+len(other)
        prob = sum(math.comb(n,i) for i in range(len(only),n+1))/2**n
        report['columns'] = dict(source_only=only,rearranged_only=other,both=both,neither=24-n-both,
                                 one_sided=prob,verdict='ORDER_MATTERS' if prob<=.05 else 'NOT_SHOWN')
    with out.open('x',encoding='utf8') as f:
        f.write(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ('key','scores','out'):
        p.add_argument(field,type=Path)
    p.add_argument('--collect',type=Path)
    p.add_argument('--columns',action='store_true')
    a=p.parse_args()
    if a.collect:
        collect(a.collect,a.scores)
    score(a.key,a.scores,a.out,a.columns)
