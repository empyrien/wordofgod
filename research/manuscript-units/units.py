"""Locate quoted units without the library index. See plan.md.
python3 -B units.py RAW OUT v15.docx v19.docx v30.docx v32.docx v41.docx v65.docx
"""
from collections import defaultdict
import csv
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import re
import sys
from typing import NamedTuple

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'epistle-context'))
from boundary import least, page_text, tests
from network import list_witnesses, write
from typed import letters
from unit import index_runs

VOLUMES = [15,19,30,32,41,65]
SETS = {'native':[19,32,41], 'label':[30,41,65]}
REPORT = re.compile('(?:و|ف)?قوله')
STOP = re.compile('(?:و|ف)?انتهي(?:الخ)?')
K = 24


class Query(NamedTuple):
    pin: str
    family: str
    cue: int
    first: int
    last: int
    amount: int
    delta: int
    left: str
    text: str
    right: str


def pieces(pin, family, lines):
    words, pending, intervals = [], None, []
    for n, raw in lines:
        w = [letters(x) for x in raw]
        if w and STOP.fullmatch(w[-1]) and pending:
            p,lo = pending
            intervals.append((p,p+1,n,lo,len(words)+len(w)-1))
            pending = None
        words.extend(w)
        if any(REPORT.fullmatch(t) for t in w[-7:]):
            pending = (n,len(words))
    for p,first,last,lo,hi in intervals:
        if lo < 30 or hi-lo < 60 or len(words)-(hi+1)<30:
            continue
        for d in (0,-30,30):
            a,b = lo+d,hi+d
            yield Query(pin,family,p,first,last,hi-lo,d,
                        ''.join(words[max(0,a-130):a])[-100:],
                        ''.join(words[a:b]), ''.join(words[b:b+130])[:100])


def sources(raw):
    fam = {x['pin']:x['family'] for x in csv.DictReader((raw/'records.csv').open(encoding='utf8'))
           if re.fullmatch('BH[0-9]+',x['pin'])}
    q = defaultdict(list)
    for line in (raw/'forms.tsv').open(encoding='utf8'):
        if line.partition('\t')[0] not in fam:
            continue
        pin,n,*w = line.split()
        q[pin].append((int(n),w))
    return [x for p in sorted(q) for x in pieces(p,fam[p],sorted(q[p]))]


def edge_seeds(items):
    edges = defaultdict(list)
    for i,c in enumerate(items):
        size = len(c.text)
        for side,indices in enumerate((range(min(50,size-K+1)),range(max(size-50-K+1,0),size-K+1))):
            for start in indices:
                edges[c.text[start:start+K]].append((i,side,start))
    return edges


def aligned_regions(s, items, edges):
    # Each end can shift from its implied position by at most the edit budget.
    found = defaultdict(lambda: [set(),set()])
    for i in range(len(s)-K+1):
        for k,side,j in edges.get(s[i:i+K], ()):
            found[k][side].add(i-j)
    for k in sorted(found):
        starts,stops = found[k]
        n = len(items[k].text)
        slack = 12*n//100
        for b in sorted(stops):
            if any(abs(b-a)<=slack for a in starts):
                yield k,max(0,b-slack),min(len(s),b+n+slack)


def chain(runs):
    # Coverage by a chain of non-crossing runs. Trim overlaps before adding.
    scores = []
    for j,i,n in sorted(runs):
        score = n
        for a,b,s in scores:
            d = max(0,a-j,b-i)
            if d<n:
                score = max(score,s+n-d)
        scores.append((j+n,i+n,score))
    return max((s for _,_,s in scores),default=0)


def extends(source, page):
    return any(source[j:j+K] in page for j in range(len(source)-K+1))


def matches(items, edges, s):
    handled = set()
    for k,lo,hi in aligned_regions(s,items,edges):
        c = items[k]
        q = c.text
        cost,end = least(q,s[lo:hi])
        b = lo+end
        if cost*100>12*len(q):
            continue
        rc,clen = least(q[::-1],s[lo:b][::-1])
        assert rc == cost
        a = b-clen
        if (k,a,b) in handled:
            continue
        handled.add((k,a,b))
        runs = list(index_runs(q,K)(s[a:b]))
        length = chain(runs)
        strong = (length*10>=7*len(q) and any(i<50 for i,j,n in runs)
                  and any(i+n>len(q)-50 for i,j,n in runs))
        before = extends(c.left,s[max(0,a-140):a])
        after = extends(c.right,s[b:b+140])
        yield k,a,b,cost,length,int(strong),int(before),int(after),int(strong and not (before or after))


def check():
    tests()
    assert chain([(0,0,26),(23,23,31)])==54
    assert chain([(0,42,26),(32,0,38)])==38
    assert chain([])==0
    src = [(1,['س']*30+['قوله','العزيز']),(2,['ن']*80+['انتهى']),(3,['ى']*31)]
    assert [c.delta for c in pieces('a','b',src)] == [0,-30,30]
    import random
    r = random.Random(671)
    w = [''.join(r.choices('abcdefghijklm',k=6)) for _ in range(230)]
    examples = [Query('a','b',1,2,3,120,d,''.join(w[:42+d])[-100:],
                      ''.join(w[42+d:162+d]),''.join(w[162+d:])[:100]) for d in (0,-30,30)]
    e = edge_seeds(examples)
    q = examples[0].text
    for z in [q, q[:202]+'xyz'+q[203:]]:
        assert [(m[0],m[-1]) for m in matches(examples,e,'///'+z+'///')]==[(0,1)]
    assert all(m[-1]==0 for m in matches(examples,e,''.join(w)))
    assert not list(matches(examples,e,'///'+q[:512]+'///'))


def paired(scores):
    exact = {f for f,d in scores if not d}
    shifted = {f for f,d in scores if d}
    a,b = len(exact-shifted), len(shifted-exact)
    tail = sum(comb(a+b,i) for i in range(a,a+b+1))/(2**(a+b)) if a+b>=10 else None
    return dict(predicted_only=a,shifted_only=b,both=len(exact&shifted),
                discordant=a+b,one_sided_tail_if_enough=tail)


def main(raw,out,*docs):
    check()
    assert len(docs)==len(VOLUMES)
    out.mkdir()
    items = sources(raw)
    assert len(items)%3==0
    edges = edge_seeds(items)
    fields = 'pin family cue first last words shift'
    write(out,'queries.csv',fields+' letters',[(*c[:7],len(c.text)) for c in items])
    qual = set()
    results,sizes = [],{}
    for v,path in zip(VOLUMES,docs):
        s,loc = page_text(path)
        sizes[v] = dict(letters=len(s),sha256=sha256(s.encode()).hexdigest())
        for i,a,b,d,r,ok,l,h,passed in matches(items,edges,s):
            c = items[i]
            results.append((v,c,a,b,d,r,ok,l,h,passed,loc[a],loc[b-1]))
            if passed:
                qual.add((v,c.family,c.delta))
    # Only now consult the index, after assessment of both edges.
    catalog = {r['PIN']:r for r in csv.DictReader((raw/'catalog.csv').open(encoding='utf-8-sig'))}
    shelves,_ = list_witnesses(catalog)
    matches_table = []
    for v,c,a,b,d,r,ok,l,h,passed,start,last in results:
        cites = [z[2] for z in shelves['INBA'+str(v),'page'] if z[1]==c.pin]
        matches_table.append([v,*c[:7],len(c.text),a,b,d,r,ok,l,h,passed,*start,*last,' '.join(cites)])
    write(out,'matches.csv','volume '+fields+' letters begin end cost covered aligned left right passed start_page start_docx end_page end_docx catalogue',matches_table)
    known = any(v==15 and c.pin=='BH00043' and c.first==37 and c.last==77 and c.delta==0 and passed
                for v,c,a,b,d,r,ok,l,h,passed,start,last in results)
    output = dict(queries=len(items)//3,hosts=len({c.pin for c in items}),families=len({c.family for c in items}),
                  control_found=known,volumes=sizes,comparisons={})
    for name,group in SETS.items():
        data = paired([(f,d) for v,f,d in qual if v in group])
        data['volumes'] = group
        data['neither'] = output['families']-data['predicted_only']-data['shifted_only']-data['both']
        if not known:
            data['one_sided_tail_if_enough'] = None
        output['comparisons'][name] = data
    (out/'summary.json').write_text(json.dumps(output,indent=2)+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
