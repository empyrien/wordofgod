"""Check positional comparators, morphology and orders without reading external files."""
from pathlib import Path
from collections import Counter, defaultdict
from bisect import bisect_right
from itertools import accumulate
import re, sys, hashlib, json, argparse

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'attestations'))
from quotations import load, normalize, clean, LETTERS

REF = clean('سبحانك يا هو يا من هو هو يا من ليس احد الا هو')
BELL = 'BH00759'
CUE = 'BB00005'
PROBES = {
    'letter': 'رقم لعبد الله الذي سمي بمحمد قبل علي',
    'departure': 'هاجر الي الله وانقطع عن هواه',
    'lamp': 'اسئلك بسراج الذي اشتعل في قطب الاكوان',
    'female': 'بان تحفظ اماءك في سرادق عصمتك',
    'female2': 'بان تحفظ امائك في سرادق عصمتك',
    'male': 'بان تحفظ عبادك في سرادق عصمتك',
    'circle': 'دايره منيعه مكنونه مخزونه',
    'circle2': 'دائره منيعه مكنونه مخزونه',
    'circle3': 'دائره مكنونه',
    'title': 'اية اقتدار',
    'first': 'لا تاخذه سنه ولا نوم',
    'join': 'بما لاح جمال الوجه عن تحت الحجبات',
    'join2': 'بما لاح جمال الامر عن خلف الحجبات',
    'veil': 'حجاب الفعل',
    'noun': 'اسم الكيان',
}
START = re.compile('^[وفبلكست]*(?:ال)?(?:تبد|ابتد)')
STOP = re.compile('^[وفبلكست]*(?:ال)?(?:ختم|تختم)')
END = re.compile('^[وف]?(?:ال)?مستقدم$')
BEGIN = re.compile('^[وف]?(?:ال)?قدم$')


def ngrams(tokens):
    for n in range(2,5):
        if len(tokens) < n:
            continue
        p = tuple(tokens[:n])
        offsets = [j+1 for j in range(len(tokens)-n+1) if tuple(tokens[j:j+n]) == p]
        if len(offsets) == 4:
            yield [" ".join(p), offsets]


def clusters(t, terms):
    locations = sorted((m.start(), expr) for expr in terms for m in re.finditer(expr,t))
    for i,(a,_) in enumerate(locations):
        seen = set()
        for b,term in locations[i:]:
            if b-a > 60:
                break
            seen.add(term)
            if len(seen) == len(terms):
                yield a,b
                break


def main(root):
    out = defaultdict(list)
    out['probes'] = {p:[] for p in PROBES}
    counts = Counter()
    distinct = defaultdict(set)
    formulas = defaultdict(list)
    for k,pars in load(root):
        if k[:2] not in ('BB','BH'):
            continue
        counts[k[:2]] += 1
        normalized = [normalize(p) for p in pars]
        lines = [p.replace(' ','').translate(LETTERS) for p in normalized]
        words = [p.split() for p in normalized]
        text = ''.join(lines)
        fingerprint = hashlib.sha256(text.encode()).hexdigest()
        distinct[k[:2]].add(fingerprint)
        beginnings = []
        for off in range(min(2,len(words))):
            ts = [t for row in words[off:off+80] for t in row][:80]
            beginnings.extend([[off+1]+z for z in ngrams(ts)])
        if beginnings:
            out['four'].append([k,beginnings])
        suffixes = defaultdict(list)
        for j,s in enumerate(lines,1):
            # Count unmodified and optional-final-fa spellings. Do not remove
            # the final consonant of a normal word from the unmodified test.
            for tail in {s,s.removesuffix('ف')}:
                if len(tail)>=24:
                    suffixes[tail[-24:]].append(j)
        for suffix,nums in suffixes.items():
            if len(nums)==28:
                out['twenty_eight'].append([k,suffix,nums])
        if REF in text:
            out['refrain'].append([k,text.count(REF)])
        if beginnings or any(len(nums)==28 for nums in suffixes.values()) or REF in text:
            formulas[fingerprint].append(k)
        if k==BELL:
            layout = []
            for j,(p,s) in enumerate(zip(normalized,lines),1):
                part = s.partition(REF)[0]
                layout.append(dict(paragraph=j,letters=len(s),words=len(p.split()),
                    refrain=s.count(REF),following=s.partition(REF)[2],
                    address=part.startswith('انيا'),bima=part.count('بما'),
                    core=len(part)))
            out['bell'] = layout
        starts = [0]+list(accumulate(map(len,lines)))
        for tag,expr in PROBES.items():
            needle = clean(expr)
            if needle in text:
                out['probes'][tag].extend([[k,bisect_right(starts,m.start())] for m in re.finditer(needle,text)])
        for label,terms in [('verb',['حجاب','فعل','اسم']),('kiyan',['كيان','كنت','ازل','قدم'])]:
            for a,b in clusters(text,terms):
                out[label].append([k,bisect_right(starts,a),bisect_right(starts,b),b-a])
        stream = [t for row in words for t in row]
        boundaries = [0]+list(accumulate(map(len,words)))
        loc = lambda i: [bisect_right(boundaries,i), i-boundaries[bisect_right(boundaries,i)-1]+1]
        last = None
        for j,w in enumerate(stream):
            if BEGIN.fullmatch(w):
                last = j
            if END.fullmatch(w):
                row = dict(pin=k,at=loc(j),end=w)
                if last is not None and j-last<=300:
                    run = stream[last:j+1]
                    vocab = Counter(run)
                    row.update(start=loc(last),first=stream[last],words=len(run),different=len(vocab),
                               occurrences=sum('قدم' in t for t in run),
                               article=sum('قدم' in t and t.startswith('ال') for t in run),
                               forms={t:v for t,v in vocab.items() if 'قدم' in t},
                               intervening=[i+1 for i,t in enumerate(run) if 'قدم' not in t],
                               start_direction=any(START.match(t) for t in run),
                               end_direction=any(STOP.match(t) for t in stream[last:j+4]))
                out['endpoints'].append(row)
            if START.match(w):
                for end in range(j+1,min(j+13,len(stream))):
                    if STOP.match(stream[end]):
                        nearby = stream[max(0,j-35):end+36]
                        out['pairs'].append([k,loc(j),loc(end),w,stream[end],end-j,
                                              any('عدد' in x for x in nearby)])
        for m in re.finditer('مستقدم',text):
            out['inclusive'].append([k,bisect_right(starts,m.start())])
    out['counts'] = dict(counts)
    out['distinct'] = {k:len(v) for k,v in distinct.items()}
    out['duplicates_in_screen'] = [q for q in formulas.values() if len(q)>1]
    return dict(out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('collection',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    report = main(args.collection)
    target = HERE/'screen.json'
    raw = (json.dumps(report,sort_keys=True,ensure_ascii=False,indent=1)+'\n').encode()
    if args.write:
        target.write_bytes(raw)
    if raw != target.read_bytes():
        raise ValueError('screen.json differs')
    print({k:len(v) for k,v in report.items()})
    print(len(raw),hashlib.sha256(raw).hexdigest())
