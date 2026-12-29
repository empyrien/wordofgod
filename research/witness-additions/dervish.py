"""Daystar, BH01585. Run from project root with PREPARED_INVENTORY PRIVATE_SCAN OUT."""
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import json
from math import comb, gcd, factorial
from pathlib import Path
import random
import re
import sys

from gather_sites import HERE, letters, paras, read, write
from refrains import ABJAD, distance

P = tuple(range(1, 26))
OPEN = letters('هوالله')
CLOSE = letters('فیاطوبی ل')
WEIGHTS = {letters(c): v for c,v in ABJAD.items()}


def documents(raw):
    data = {}
    for s in (raw/'forms.tsv').open(encoding='utf8'):
        if s.startswith('BH01585\t'):
            _,i,*tokens = s.split()
            data[int(i)] = tokens
    assert tuple(data) == P
    return data


def classify(tokens,ordered=False):
    w = [letters(t) for t in tokens]
    # Literal reading after hu allah, even when an extended title follows.
    if w[0] == OPEN:
        h, skip, head = 'god', 1, 1
    elif w[0]+w[1] == OPEN:
        h = {'المقصود':'god-desired', 'المحبوب':'god-beloved'}[w[2]]
        skip, head = 2, 3
    else:
        h = {'ايدرويش':'dervish','ايعلي':'ali','ايمطرز':'adorned',
             'هوالمحبوب':'beloved'}[w[0]+w[1]]
        skip, head = None, 3 if h == 'adorned' else 2
    terms = w[head:]
    end, tail = None, 'absent'
    if 'فيا' in w:
        k = w.index('فيا')
        assert w[k+1] == 'طوبي'
        tail = {'لك':'singular', 'لكم':'plural', 'لمن':'whoever'}[w[k+2]]
        end = k + 3 + int(w[k+3] == 'ان')
        terms = w[head:k] + w[end:]
    return dict(opening=h, blessing=tail, open_word=skip+1 if skip else '',
                after_open=tokens[skip] if skip else '', blessing_word=end+1 if end else '',
                after_blessing=tokens[end] if end else ''), (terms if ordered else set(terms))


def split(volume, data):
    """Independent cut on headings in electronic companions. No phrase supplied from PI."""
    if volume == 19:
        material = ' '.join(data[175:221])
    else:
        material = ' '.join(data[376:380])
    material = re.sub(r'\*+\s*ص\s*\d+\s*\*+', '', material)
    s = letters(material)
    s = s[s.index(OPEN+letters('شمس')):].split(letters('مقابله شد'))[0]
    # The first line at a page turn can be copied at the foot of the previous leaf.
    if volume == 19:
        for phrase in (letters('ای درویش'),OPEN):
            assert s.count(phrase*2) == 1
            s = s.replace(phrase*2, phrase)
    starts = ['هوالله','هوالمحبوب','هوالحمبوب','ای درویش','ای علی','ای مطرز']
    cuts = [m.start() for m in re.finditer('|'.join(map(letters,starts)),s)] + [len(s)]
    pieces = [s[i:j] for i,j in zip(cuts,cuts[1:])]
    assert len(pieces) == 25
    return pieces


def evaluate(a, pi):
    ds = sorted((Fraction(distance(a,b),max(len(a),len(b))),i) for i,b in pi.items())
    (cost, i), (alt, j) = ds[:2]
    return dict(closest=i, next=j, chars=len(a), starts=int(a.startswith(OPEN)),
                formula_count=a.count(CLOSE), edits=distance(a,pi[i]),
                best_fraction=round(float(cost),5), next_fraction=round(float(alt),5),
                unique=int(cost < alt))


def match(scan, docs, out):
    with_margin = []
    pi = {i:letters(''.join(ts)) for i,ts in docs.items()}
    paths = {int(t['witness']): Path(t['docx']) for t in read(scan/'prep/witness-manifest.tsv')}
    for v in (19,32):
        pieces = split(v, paras(paths[v]))
        variants = [('unmoved', pieces)]
        if v == 19:
            # Preserve the order in electronic paragraph 194 as a control, then
            # remove only the text actually present in parentheses, not the rest of 12.
            note = letters(paras(paths[v])[194])
            assert pieces[10].endswith(letters('انی انا الله')) and pieces[11].startswith(note)
            assert pieces[11][len(note):].startswith(letters('الهک و اله العالمین'))
            new = pieces[:6]+[note]+pieces[6:10]+[pieces[10]+pieces[11][len(note):]]+pieces[12:]
            assert sorted(''.join(new)) == sorted(''.join(pieces))
            variants.append(('margin_after_six',new))
        for kind, parts in variants:
            for i,a in zip(P,parts):
                with_margin.append(dict(volume=v, reading=kind, position=i, **evaluate(a, pi)))
    write(out/'nearest.csv', 'volume reading position closest next chars starts formula_count '
          'edits best_fraction next_fraction unique',with_margin)
    return with_margin


def paths():
    turns = set()
    def add(cells):
        for _ in range(4):
            for path in (cells,[(r,4-c) for r,c in cells]):
                ids = tuple(5*r+c+1 for r,c in path)
                assert tuple(sorted(ids)) == P
                turns.update((ids,ids[::-1]))
            cells = [(c,4-r) for r,c in cells]
    for alt in (False,True):
        add([(r,(4-c if alt and r%2 else c)) for r in range(5) for c in range(5)])
        add(sorted(((r,c) for r in range(5) for c in range(5)),
                   key=lambda p:(sum(p), -p[0] if alt and sum(p)%2 else p[0])))
    spiral = []
    for i in (0,1):
        for k in range(i,4-i):spiral.append((i,k))
        for k in range(i,4-i):spiral.append((k,4-i))
        for k in range(4-i,i,-1):spiral.append((4-i,k))
        for k in range(4-i,i,-1):spiral.append((k,i))
    add(spiral+[(2,2)])
    for step in range(1,25):
        if gcd(25,step)==1:turns.add(tuple(1+(i*step)%25 for i in range(25)))
    transformations = set()
    for t in turns:
        inverse = {v:i for i,v in enumerate(t,1)}
        for u in turns:
            new = tuple(inverse[v] for v in u)
            if new[0] == 1 and new[-1] == 25:
                transformations.add(new)
    return sorted(turns),sorted(transformations)

@lru_cache(None)
def mahonian(n,k):
    if k<0 or k>n*(n-1)//2:return 0
    if n<=1:return int(k==0)
    return sum(mahonian(n-1,k-i) for i in range(n))


def sample(rng, total):
    remaining = list(P[1:-1])
    seq = [1]
    # Uniform rank among the possible arrangements with the given inversion sum.
    rank = rng.randrange(mahonian(len(remaining),total))
    while remaining:
        for i in range(len(remaining)):
            m = mahonian(len(remaining)-1,total-i)
            if rank<m:
                total -= i
                seq.append(remaining.pop(i))
                break
            rank -= m
        else:raise AssertionError
    assert total==rank==0
    return tuple(seq+[25])


def inspect(words, alt, out):
    freq = Counter(w for bag in words.values() for w in sorted(bag))
    docs = {i:{w for w in bag if freq[w]<=5} for i,bag in words.items()}
    vals = {w:sum(WEIGHTS[c] for c in w) for bag in docs.values() for w in bag}
    links = {}
    all_rows = []
    for i,j in combinations(P,2):
        pairs = [(x,y) for x in docs[i] for y in docs[j] if x!=y]
        links[i,j] = links[j,i] = (
            len(docs[i]&docs[j]),
            sum(len(x)==len(y) and vals[x]==vals[y] for x,y in pairs),
            sum(len(x)==len(y) for x,y in pairs),
            sum(vals[x]==vals[y] for x,y in pairs))
        all_rows.append(dict(zip(('i','j','same','both','length','value'),
                                 [i,j,*links[i,j]])))
    write(out/'links.csv','i j same both length value',all_rows)
    turns, transforms = paths()
    adj = lambda order:list(zip(order,order[1:]))
    overlap = sorted(set(adj(P)) & set(adj(alt)))
    selected = {s:[] for s in ('inventory','alkan','shared')}
    for kind,edges in zip(selected,(adj(P),adj(alt),overlap)):
        selected[kind] = [dict(i=i,j=j,values=list(links[i,j])) for i,j in edges]
    def tally(edges):
        return tuple(map(sum,zip(*(links[i,j] for i,j in edges)))) if edges else (0,)*4
    def fits(aa,bb):
        return sum(x==y for x,y in zip(aa,bb))
    def score(a):
        return [sum((x-y)%2==0 for x,y in zip(P,a)), *tally(adj(a)),
                max(fits(a,b) for b in transforms)]
    inv = lambda q:sum(x>y for x,y in combinations(q,2))
    assert inv(alt) == 44 and sum(mahonian(23,k) for k in range(254))==factorial(23)
    rng = random.Random(261211)
    obs = score(alt)
    controls = []
    for _ in range(9999):
        shuffle = sample(rng,inv(alt))
        assert inv(shuffle)==inv(alt)
        controls.append(score(shuffle))
    means = [round(sum(x)/len(x),6) for x in zip(*controls)]
    p = [(1+sum(t>=o for t in pool))/10000 for o,pool in zip(obs,zip(*controls))]
    holm = [0]*len(p)
    prior = 0
    for j,i in enumerate(sorted(range(len(p)),key=p.__getitem__)):
        prior = min(1,max(prior,(len(p)-j)*p[i]))
        holm[i] = round(prior,6)
    data = dict(orders=selected,labels=['even','same','both','length','value','path'],
                inversions=inv(alt), arrangements=mahonian(23,inv(alt)),
                arbitrary_steps_and_paths=len(turns), endpoint_transforms=len(transforms),
                best_permutations=[t for t in transforms if fits(alt,t)==obs[-1]],
                shared_links=overlap, shared_counts=tally(overlap),
                inventory_counts=tally(adj(P)), observed=obs,
                control_means=means,p=p,holm=holm)
    return data


def main(raw,scan,out):
    out.mkdir(exist_ok=True)
    hands = read(HERE/'daystar-hands.csv')
    docs = documents(raw)
    inventory = []
    words = {}
    for i,d in docs.items():
        row,terms = classify(d)
        words[i] = terms
        h = hands[i-1]
        assert int(h['inventory']) == i
        for key in ('opening','blessing'):
            assert row[key] == h[key+'19'] == h[key+'32']
        inventory.append(dict(i=i,alkan=int(h['alkan']),**row))
    write(out/'offsets.csv','i alkan opening blessing open_word after_open blessing_word after_blessing',
          inventory)
    alt = tuple(r['i'] for r in sorted(inventory,key=lambda r:r['alkan']))
    assert sorted(int(r['alkan']) for r in hands)==list(P)
    first = [r['i'] for r in inventory if r['open_word']]
    last = [r['i'] for r in inventory if r['blessing_word']]
    a,b,k = len(first),len(last),len(set(first)&set(last))
    p = sum(comb(a,j)*comb(25-a,b-j) for j in range(k,min(a,b)+1))/comb(25,b)
    data = dict(openings=first,blessings=last,overlap=k,expected=a*b/25,one_sided=p)
    rows = match(scan,docs,out)
    for v,t in ((19,'unmoved'),(19,'margin_after_six'),(32,'unmoved')):
        sub = [r for r in rows if r['volume']==v and r['reading']==t]
        data[str(v)+'_'+t] = dict(unique=sum(r['unique'] for r in sub),
            best_agrees=sum(r['closest']==r['position'] and r['unique'] for r in sub),
            formula_open=sum(r['starts'] for r in sub),
            formula_close=sum(r['formula_count'] for r in sub))
    data.update(inspect(words,alt,out))
    (out/'results.json').write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    print('Daystar, two orders and two counts',a,b,k)


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
