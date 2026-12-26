"""Find repeated formulae and compare their intervening language, without a third text.

python3 -B refrains.py PRIVATE_SCAN OUTPUT [PRIVATE_NOTES [COMPILED_MATCHER]]
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate
import json
from pathlib import Path
import random
import string
import subprocess
import sys

from gather_sites import read, write, letters, HERE
sys.path.insert(0, str(HERE.parent / 'hidden-words-order'))
from score import ABJAD

ALPHA = ''.join(chr(x) for x in range(ord('ء'),ord('غ')+1)) + ''.join(chr(x) for x in range(ord('ف'),ord('ي')+1)) + 'پچژگ'
TRAN = dict(zip(string.ascii_letters + string.digits, ALPHA))
UNPACK = str.maketrans(TRAN)
SEED = 261208
WIDTH = 8


def marker(text, minimum=9, maximum=None):
    # Counts of overlapping windows. Reject any marker that overlaps itself here.
    if len(text) < minimum*WIDTH:
        return
    counts = Counter(text[i:i+WIDTH] for i in range(len(text)-WIDTH+1))
    targets = {k:v for k,v in counts.items() if v>=minimum and (maximum is None or v<=maximum)}
    if not targets:
        return
    starts = defaultdict(list)
    for i in range(len(text)-WIDTH+1):
        k = text[i:i+WIDTH]
        if k in targets:
            starts[k].append(i)
    best = None
    for k,p in starts.items():
        intervals = [b-a for a,b in zip(p,p[1:])]
        usable = sum(25<=n<=180 for n in intervals)
        if min(intervals) < WIDTH or usable*2 <= len(intervals):
            continue
        if best is None or usable > best[0]:
            best = usable, p, k
    return best


def marks(text, k):
    i = 0
    while (i:=text.find(k,i)) >= 0:
        yield i
        i += len(k)


def list_markers(prep):
    q = {}
    by_mark = defaultdict(list)
    for row in (prep/'records.tsv').open():
        pin, fam, line = row.rstrip('\n').split('\t')
        if fam == 'BH00729' or pin == 'BH00729':
            continue
        s = line.replace(' ','')
        choice = marker(s)
        if choice:
            usable,p,k = choice
            q[pin] = (fam,usable,p,k,s)
            by_mark[k].append(pin)
    return q, by_mark


def all_volumes(prep, by_mark, minimum=7):
    for line in (prep/'witnesses.tsv').open():
        v,fam,words = line.rstrip('\n').split('\t')
        words = words.split()
        starts = list(accumulate(map(len, words), initial=0))
        text = ''.join(words)
        locations = defaultdict(list)
        for i in range(len(text)-WIDTH+1):
            k = text[i:i+WIDTH]
            if k in by_mark:
                m = locations[k]
                if not m or i >= m[-1] + WIDTH:
                    m.append(i)
        for k,p in locations.items():
            if len(p)>=minimum:
                yield v,starts,text,k,p


def few(a,b):
    # Identical or one unit edit apart. Linear even for long paragraphs.
    if len(b)>len(a):
        a,b = b,a
    if len(a)-len(b)>1:
        return False
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:
            return a[i+1:]==b[i+int(len(a)==len(b)):]
    return True


def units(s,p):
    original = [s[i+WIDTH:j] for i,j in zip(p,p[1:])]
    keep = [i for i,x in enumerate(original) if i==0 or not few(original[i-1],x)]
    return [p[i]+WIDTH for i in keep], [original[i] for i in keep]


@lru_cache(1500)
def table(s):
    bits = {}
    for i,c in enumerate(s):
        bits[c] = bits.get(c,0) | (1<<i)
    return bits


def distance(a,b):
    # Global unit-cost Levenshtein distance with a bit-vector of column changes.
    if len(a)>len(b):
        a,b = b,a
    if not a:
        return len(b)
    equal = table(a)
    score = len(a)
    top = 1 << (score-1)
    mask = (top << 1)-1
    pos,neg = mask,0
    for c in b:
        eq = equal.get(c,0)
        v = eq | neg
        h = (((eq & pos)+pos) ^ pos) | eq
        ph, mh = neg | ~(h|pos), pos & h
        score += bool(ph & top)-bool(mh & top)
        ph = (ph << 1) | 1
        mh <<= 1
        pos, neg = (mh | ~(v | ph)) & mask, ph & v
    return score


def test_cost():
    from poems import cost
    rng = random.Random(873061)
    for i in range(360):
        a = ''.join(rng.choices('abcd',k=rng.randrange(i//2+1)))
        b = ''.join(rng.choices('abcd',k=rng.randrange(i//2+1))) if i%2 else a[:len(a)//2]+'a'+a[len(a)//2:]
        expected = cost(a,b)
        assert distance(a,b) == expected and few(a,b)==(expected<=1)


def candidates(xs,ys):
    # Exact length lower bound. Empty strings stay in the sequence but
    # cannot win an anchor. One copy of the same target may serve many rows.
    lookup = defaultdict(list)
    for j,y in enumerate(ys):
        if y:
            lookup[y].append(j)
    targets = sorted([(len(y),y) for y in lookup])
    lengths = [n for n,y in targets]
    edges = []
    for i,x in enumerate(xs):
        m = len(x)
        if m==0:
            continue
        low,high = bisect_right(lengths,(7*m-1)//10), bisect_right(lengths,10*m//7)
        for n,y in targets[low:high]:
            d = distance(x,y)
            if 10*d<=3*max(m,n):
                edges.extend((i,j,d,max(m,n)) for j in lookup[y])
    return edges


class Matcher:
    """Keep the optional C++ text comparator alive for the whole run."""
    def __init__(self, path=None):
        self.child = None
        if path is not None:
            self.child = subprocess.Popen([str(path.resolve())],stdin=subprocess.PIPE,
                                          stdout=subprocess.PIPE,text=True)
    def close(self):
        if self.child:
            self.child.stdin.close()
            self.child.stdout.close()
            if self.child.wait():
                raise RuntimeError("Interval matcher failed")
    def __call__(self,xs,ys):
        if not self.child:
            return candidates(xs,ys)
        self.child.stdin.write(f"{len(xs)} {len(ys)}\n")
        self.child.stdin.writelines(s+'\n' for s in xs)
        self.child.stdin.writelines(s+'\n' for s in ys)
        self.child.stdin.flush()
        rows = []
        for line in self.child.stdout:
            if line=='.\n':
                return rows
            rows.append(tuple(map(int,line.split())))
        raise RuntimeError("Incomplete reply from interval matcher")


def verify(matcher):
    rng = random.Random(8121)
    for n in (0,1,7,9,21,32,60,63,64,65,90,126,127,128,129,137,256,305,1004,2538):
        a = ''.join(rng.choices('abcdEfgHI',k=n))
        test = [a, a[3:], a[:n//2]+'cab'+a[n//2:], a[:-1], a[::-1],
                ''.join(rng.choices('abcdEfgHI',k=n))]
        for _ in range(4):
            b = list(a)
            for j in range(rng.randint(0,n//2)):
                z = rng.randrange(len(b)+1)
                b[z:z+rng.randrange(2)] = list(rng.choice(['','w','b']))
            test.append(''.join(b))
        assert sorted(matcher([a,a[::-1]],test)) == sorted(candidates([a,a[::-1]],test))


def mutual(edges, drop_x=None,drop_y=None):
    best = {}
    def offer(k,other,d,n):
        if k not in best or d*best[k][2] < best[k][1]*n:
            best[k] = other,d,n
        elif d*best[k][2] == best[k][1]*n:
            best[k] = None,d,n
    for i,j,d,n in edges:
        if i!=drop_x and j!=drop_y:
            offer(('x',i),j,d,n)
            offer(('y',j),i,d,n)
    return sorted((i,j) for (side,i),(j,d,n) in best.items()
                  if side=='x' and j is not None and best['y',j][0]==i)


def ordered(pairs):
    return all(b<d for (a,b),(c,d) in zip(pairs,pairs[1:]))


def gaps(pairs):
    for (a,b),(c,d) in zip(pairs,pairs[1:]):
        if c==a+2 and d==b+1:
            yield 'record',a+1,b
        if d==b+2 and c==a+1:
            yield 'companion',b+1,a


def artificial(pairs,edges,number):
    # Drop the inventory unit on the left and the companion unit on the right.
    eligible = [h for h in range(1,len(pairs)-1) if
                all(pairs[h-1][i]+1==pairs[h][i]==pairs[h+1][i]-1 for i in (0,1))]
    choices = [(a,b) for u,a in enumerate(eligible) for b in eligible[u+1:] if b-a>=2]
    if not choices:
        return {}
    a,b = min(choices,key=lambda h:(sum(abs(2*z+1-len(pairs)) for z in h),h[1]-h[0],h))
    g,h = pairs[a][0],pairs[b][1]
    short = mutual(edges,g,h)
    observed = {(side,u-int(u>(g if side=='record' else h)),v-int(v>(h if side=='record' else g)))
                for side,u,v in gaps(pairs)}
    expected = {('companion',pairs[a][1],g-1), ('record',pairs[b][0]-1,h-1)}
    remapped = [(i-int(i>g),j-int(j>h)) for i,j in short]
    ok = (ordered(remapped) and len(remapped)>=6
          and 2*(remapped[-1][0]-remapped[0][0]+1)>number-1)
    found = set(gaps(remapped)) if ok else set()
    return {'drop_record':g,'drop_companion':h,'still_ordered':int(ok),
            'restored':len(found&expected),'extra':len(found-observed-expected),
            'strict':int(ok and expected<=found and not (found-observed-expected))}


def private_text(s):
    return s.translate(UNPACK)


def write_scan(prep,out,notes,matcher):
    q, by_mark = list_markers(prep)
    probes = [dict(pin=h,family=f,offset=p[0],marker_count=len(p),usable=n)
              for h,(f,n,p,k,s) in q.items()]
    write(out/'markers.csv','pin family offset marker_count usable',probes)
    rng = random.Random(SEED+1)
    rows, singles, chosen = [],[],{}
    cm = defaultdict(list)
    for r in read(prep/'coordinates.tsv'):
        cm[r['witness']].append((int(r['word_offset']),r['page'],r['paragraph']))
    for v,starts,text,k,p in all_volumes(prep,by_mark):
        yp,ys = units(text,p)
        for pin in by_mark[k]:
            fam,usable,xx,kx,s = q[pin]
            xp,xs = units(s,xx)
            edges = matcher(xs,ys)
            pairs = mutual(edges)
            shuffled = list(range(len(ys)))
            rng.shuffle(shuffled)
            random_pairs = [(i,shuffled[j]) for i,j in pairs]
            span = pairs[-1][0]-pairs[0][0]+1 if pairs else 0
            coverage = len(pairs)>=6 and span*2>len(xs)
            accept = coverage and ordered(pairs)
            record = dict(pin=pin,family=fam,volume=v,x=len(xs),y=len(ys),span=span,matches=len(pairs),
                          coverage=int(coverage),ordered=int(ordered(pairs)),accept=int(accept),
                          shuffled=int(coverage and ordered(random_pairs)))
            rows.append(record)
            if not accept:
                continue
            record.update(artificial(pairs,edges,len(xs)))
            record.update(record_only=0,companion_only=0)
            begin,end = pairs[0][1],pairs[-1][1]+1
            record.update(start=yp[begin],end=yp[end-1]+len(ys[end-1]))
            for side,u,t in gaps(pairs):
                record[side+'_only'] += 1
                if side=='record':
                    i,j = u,t
                    middle = xs[i]
                    point = yp[j] + len(ys[j])
                    missing = ys[j]+k+ys[j+1]
                    long = xs[i-1]+k+middle+k+xs[i+1]
                else:
                    i,j = t,u
                    middle = ys[j]
                    point = yp[j]
                    missing = xs[i]+k+xs[i+1]
                    long = ys[j-1]+k+middle+k+ys[j+1]
                # Raw locations are conditional on no collapsed unit inside this join.
                a = i-int(side=='record')
                b = j-int(side=='companion')
                intact = (s[xp[a]:xp[i+1]+len(xs[i+1])]==(long if side=='record' else missing)
                          and text[yp[b]:yp[j+1]+len(ys[j+1])]==(missing if side=='record' else long))
                word = bisect_right(starts,point)-1
                at = cm[v][bisect_right(cm[v],(word,'~','~'))-1]
                singles.append(dict(pin=pin,family=fam,volume=v,only=side,unit=u,opposite_left=t,
                                    extra_letters=len(middle)+WIDTH,contiguous=int(intact),
                                    record_char=xp[i],witness_char=point,word=word,page=at[1],para=at[2]))
                if notes:
                    print(len(singles),pin,v,at,side,private_text(k),file=notes)
                    print(private_text(missing),file=notes)
                    print(private_text(long),file=notes)
            key = (len(pairs),-int(v))
            if pin not in chosen or key>chosen[pin][0]:
                chosen[pin] = (key,fam,v,xs,ys[begin:end],[(i,j-begin) for i,j in pairs])
    write(out/'pairs.csv','pin family volume x y span matches coverage ordered accept shuffled drop_record drop_companion still_ordered restored extra strict record_only companion_only start end', rows)
    write(out/'singletons.csv','pin family volume only unit opposite_left extra_letters contiguous record_char witness_char word page para',singles)
    return chosen


def weight_analysis(chosen,out):
    """Test real weights against 999 tables. Family first, then equal record weight."""
    import numpy as np
    chars = ''.join(ABJAD)
    labels = [letters(c) for c in chars]
    assert len(set(labels))==len(labels)
    value = [ABJAD[c] for c in chars]
    tables = [list(value)]
    rng = random.Random(SEED)
    for _ in range(999):
        tables.append(rng.sample(value,len(value)))
    weights = np.array(tables,dtype=np.int64).T
    def at(s):
        cnt = Counter(private_text(s))
        assert not set(cnt).difference(labels)
        return [cnt[c] for c in labels]
    rows, per_record = [], {}
    for pin,(_,family,v,xs,ys,pairs) in sorted(chosen.items()):
        diff = [(i,j) for i,j in pairs if xs[i]!=ys[j]]
        if not diff:
            continue
        mat = np.asarray([at(y) for y in ys],dtype=np.int64)
        y_values = mat @ weights
        values = np.zeros((2,len(tables)))
        naive = 0.
        lengths = np.array([len(y) for y in ys])
        for i,j in diff:
            delta = abs(y_values - (np.asarray(at(xs[i]))@weights))
            length = abs(lengths-len(xs[i]))
            tied = length == length.min()
            by_length = int(tied[j])/tied.sum()
            naive += by_length
            wins = delta==delta.min(axis=0)
            first = wins[j]/wins.sum(axis=0)
            values[0] += first
            if tied[j]:
                z = delta[tied]
                near = z == z.min(axis=0)
                plus = (delta[j] == z.min(axis=0))/near.sum(axis=0)
            else:
                plus = np.zeros(len(tables))
            values[1] += plus
            rows.append(dict(pin=pin, family=family, volume=v, record_interval=i,
                             companion_interval_within_run=j, alternatives=len(ys),
                             len_ties=tied.sum(), by_length=round(by_length,8),
                             by_value=round(first[0],8), length_then_value=round(plus[0],8)))
        per_record[pin] = (family, len(diff), naive/len(diff), values/len(diff))
    write(out/'values.csv','pin family volume record_interval companion_interval_within_run alternatives len_ties by_length by_value length_then_value',rows)
    results = {}
    for panel in ('BH+BB','BH','BB','AB'):
        selected = {h:r for h,r in per_record.items() if h[:2] in panel.split('+')}
        families = sorted({r[0] for r in selected.values()})
        if not selected:
            results[panel] = {'families':0}
            continue
        def mean(key):
            return np.mean([np.mean([r[key] for r in selected.values() if r[0]==f],axis=0) for f in families],axis=0)
        values = mean(3)
        p = [int((v[1:] >= v[0]-1e-12).sum()+1)/1000 for v in values]
        results[panel] = dict(records=len(selected),families=len(families),
            intervals=sum(r[1] for r in selected.values()),length=float(mean(2)),
            value=float(values[0,0]),length_then_value=float(values[1,0]),
            mean_permuted=values[:,1:].mean(axis=1).tolist(),
            raw_p=p,holm=[min(1,max(x,2*min(p))) for x in p])
    return results


def summary(out,chosen):
    rows = read(out/'pairs.csv')
    singles = read(out/'singletons.csv')
    counts = {}
    for panel in ('all','BH','BB','AB'):
        admit = lambda r: panel=='all' or r['pin'].startswith(panel)
        tests = [r for r in rows if admit(r)]
        passed = [r for r in tests if r['accept']=='1']
        masked = [r for r in passed if r['restored']!='']
        sites = [r for r in singles if admit(r)]
        def one(rows,key):return sum(int(r[key]) for r in rows)
        counts[panel] = dict(records_with_markers=sum(admit(r) for r in read(out/'markers.csv')),
            pairs=len(tests),tested_pins=len({r['pin'] for r in tests}),
            coverage=one(tests,'coverage'),ordered=len(passed),inverted=one(tests,'coverage')-len(passed),
            ordered_pins=len({r['pin'] for r in passed}), ordered_families=len({r['family'] for r in passed}),
            shuffled=one(tests,'shuffled'),masked_pairs=len(masked),
            masked_pins=len({r['pin'] for r in masked}), masked_families=len({r['family'] for r in masked}),
            restored_units=one(masked,'restored'),extras=one(masked,'extra'),strict=one(masked,'strict'),
            complementary=sum(int(r['record_only'])>0 and int(r['companion_only'])>0 for r in passed),
            record_only=one(passed,'record_only'),companion_only=one(passed,'companion_only'),
            adjacent_in_source=one(sites,'contiguous'))
    results = dict(counts=counts,weight_tests=weight_analysis(chosen,out))
    (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')


def main(scan,out,notes=None,executable=None):
    out.mkdir(parents=True,exist_ok=True)
    test_cost()
    matcher = Matcher(executable)
    f = notes.open('w') if notes else None
    try:
        verify(matcher)
        chosen = write_scan(scan/'prep',out,f,matcher)
    finally:
        matcher.close()
        if f:
            f.close()
    summary(out,chosen)
    print(len(chosen),'records with ordered runs')
    return chosen


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
