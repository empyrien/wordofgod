"""Find ordered sequences and count the transmitted units in two works of the Báb."""
from pathlib import Path
import argparse, re, hashlib, json, itertools, sys
from bisect import bisect_right
from collections import Counter
from itertools import accumulate
sys.dont_write_bytecode = True
from audit import HERE, load, normalize, clean

TAGS = ['كيان|كاين|كنت','ازل','قدم','قدر','صمد','احد']
PATTERN = re.compile('|'.join('('+t+')' for t in TAGS))
CLASS = 'KAZPSH'   # Internal labels only. Z represents q-d-m and P q-d-r.
MAX_SPAN = 160
SERIES = [
    (1088,1090,'بسم الله',['بسم اللله']),
    (1091,1092,'بالله الله',['بالله']),
    (1093,1094,'الله لا اله الا هو',[]),
    (1095,1096,'انني انا الله لا اله الا انا',['اني انا الله لا اله الا انا']),
    (1097,1098,'سبحانك اللهم ان لا اله الا انت انك انت',
     ['سبحانك الهم ان لا اله الا انت انك انت','سبحانك للهم ان لا اله الا انت انك انت'])]
# Physical opening counts, not word totals. A line wrap belongs to its first page.
# The second block includes one interlinear item on p. 328.
IMAGES = [{327:38},{327:12,328:26},{328:20,329:18},{329:17,330:21},{330:10,331:20,332:8}]
DAYS = range(5,24,3)


def lists(pars):
    result = []
    for (a,b,prefix,more),images in zip(SERIES,IMAGES):
        text = clean(' '.join(pars[a-1:b]))
        normal = clean(prefix)
        pat = '|'.join(map(clean,[prefix]+more))
        starts = list(re.finditer(pat,text))
        slots = [text[m.end():n] for m,n in zip(starts,[s.start() for s in starts[1:]]+[len(text)])]
        assert starts[0].start()==0 and all(slots)
        result.append(dict(paragraphs=[a,b],strict=text.count(normal),formula=prefix,
                           variants={i:m[0] for i,m in enumerate(starts,1) if m[0]!=normal},
                           slots=len(slots),tails=slots,print_starts=images,
                           mustaqdim=[i for i,s in enumerate(slots,1) if 'المستقدم' in s]))
    return result


def days(pars):
    p = normalize(pars[1])
    paired = p.split(' ان تصلي')[0].split(' باسمك ')[1]
    # Divide on the initial and coordinated vocatives, not on each ya.
    blocks = re.split(' ويا ', paired.removeprefix('يا '))
    pairs = []
    for j,s in enumerate(blocks,1):
        halves = s.split()
        assert halves[1:-1] in (['يا'],[])
        pairs.append([j,halves[0],halves[-1],len(halves)==3,'مست'+halves[0]==halves[-1]])
    data = []
    for i in DAYS:
        t = normalize(pars[i-1])
        w = t.split()
        joined = t.replace('و لت','ولت').split()
        split = t.replace('ياالهي','يا الهي').replace('ماتريد','ما تريد').split()
        data.append(dict(paragraph=i,day=w[4],word_19=w[18],day_index=w.index(w[4])+1,
                         raw=len(pars[i-1].split()),normalized=len(w),joined=len(joined),
                         split=len(split),domain=w[w.index('بيدك')+1],hand=w.index('بيدك')+1,
                         word_20=w[19]))
    return dict(pairs=pairs,week=data)


def screen(root):
    sites = {i:[] for i in range(2,7)}
    permutations = Counter({''.join(pm):0 for pm in itertools.permutations(CLASS)})
    counts = Counter()
    contexts = []
    examples = {}
    for k,pars in load(root):
        if k[:2] not in ('BB','BH'):
            continue
        counts[k[:2]]+=1
        if k=='BB00328':
            examples['week'] = days(pars)
        if k=='BB00005':
            examples['series'] = lists(pars)
        strings = [clean(p) for p in pars]
        starts = [0]+list(accumulate(map(len,strings)))
        text = ''.join(strings)
        loc = lambda i: [k,bisect_right(starts,i)]
        occ = [(m.start(),m.end(),CLASS[m.lastindex-1]) for m in PATTERN.finditer(text)]
        seen = set()
        for i,(pos,end,c) in enumerate(occ):
            if c=='K':
                length = 1
                for u,v,d in occ[i+1:]:
                    if v-pos>MAX_SPAN:
                        break
                    if d==CLASS[length]:
                        length+=1
                        sites[length].append(loc(pos)+[bisect_right(starts,u),v-pos])
                        if length==6:
                            break
            # All possible six-term orders from the actual local fragments.
            # Exact permutation enumeration only for sites with all six labels.
            if k=='BB00328' or i+5>=len(occ) or occ[i+5][1]-pos>MAX_SPAN:
                continue
            window = ''
            for u,v,d in occ[i:]:
                if v-pos>MAX_SPAN:
                    break
                window += d
            if len(set(window))!=6:
                continue
            contexts.append(loc(pos)+[pos,window])
            partial = {c}
            for d in window[1:]:
                partial |= {s+d for s in partial if d not in s}
            seen |= {s for s in partial if len(s)==6}
        permutations.update(seen)
    return dict(examples,counts=dict(counts),sites=sites,labels=dict(zip(CLASS,TAGS)),
                permutation_sites_outside_week=contexts,
                orders_with_hits={s:n for s,n in permutations.items() if n},
                histogram=sorted(Counter(permutations.values()).items()))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    data = screen(args.folder)
    raw = (json.dumps(data,indent=1,ensure_ascii=False,sort_keys=True)+'\n').encode()
    target = HERE/'orders.json'
    if args.write:
        target.write_bytes(raw)
    if target.read_bytes()!=raw:
        raise ValueError('orders.json differs')
    print({k:len(v) for k,v in data['sites'].items()},data['histogram'])
    print(len(raw),hashlib.sha256(raw).hexdigest())
