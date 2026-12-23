"""Count runs and intervals before looking for target lengths.

See five-numbers-plan.md and five-numbers-method.md. Run without arguments
for constructed tests, with SOURCE and an empty OUTPUT for the census.
"""
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from bisect import bisect_right
from hashlib import sha256
import csv
import sys

from ending import attach, normalize, stream

TARGETS = (5, 9, 19, 95, 361)
OPENERS = "قل يا اللهم اشهد واشهد شهد هو سبحان سبحانك الهي رب اسالك تبارك تعاليت بسم الحمد لا انت اني انا ان".split()
RANK = {w: i for i, w in enumerate(OPENERS)}
SCANS = ("short", "wide", "all45", "all400", "paragraph")
SPELLINGS = ("fold", "attach")
FEATURES = "A B C D".split()
TAGS = {
    **dict.fromkeys(("BB00126", "BB00312"), "named-star"),
    "BB00351": "circle",
    **dict.fromkeys(("BB00027", "BB00035", "BH00007", "BH04458"), "title"),
    "BB00032": "instructions",
    **dict.fromkeys(("BB00483", "BB00490", "BB00500", "BB00530"), "labels"),
}
WORK = "panel pin family spelling paragraphs words tag".split()
TRIAL = "panel pin family spelling scan candidates kept tied even slot same_letters max_answer".split()
FIELDS = ("panel pin family spelling scan first last paragraph word end_paragraph end_word folded_word cue support identical_max "
          "A B C D even tied shortest longest slot min_letters max_letters").split()


def digest(path):
    h = sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(262144), b""):
            h.update(block)
    return h.hexdigest()


def write(path, columns, rows):
    with path.open("w", encoding="utf8", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(columns)
        w.writerows(rows)


def valid(pair):
    return len(pair) == 2 and (len(pair[0]) > 1 or len(pair[1]) > 1)


def keys(rows):
    """All start offsets in one work, zero-based. Never form a key across a break."""
    offsets = defaultdict(list)
    ends = []
    j = 0
    for _, words in rows:
        for i, pair in enumerate(zip(words, words[1:])):
            if valid(pair):
                offsets[pair].append(j+i)
        j += len(words)
        ends.append(j)
    return {k:v for k,v in offsets.items() if len(v) >= 3}, ends


def candidates(offsets, ceiling, restricted):
    for key, pos in offsets.items():
        if restricted and key[0] not in RANK:
            continue
        first = 0
        for j in range(1, len(pos)):
            if not 3 <= pos[j]-pos[j-1] <= ceiling:
                if j-first >= 3:
                    yield key, pos[first:j]
                first = j
        if len(pos)-first >= 3:
            yield key, pos[first:]


def priority(item):
    key, pos = item
    return pos[0], RANK.get(key[0], len(RANK)), key


def distinct(raw, size):
    """Two cues dividing a single formula with a constant displacement count once.
    Avoid using the larger value of the response to decide which instance to take.
    """
    last = {}
    kept = []
    for _,pos in sorted(raw,key=priority):
        gaps=tuple(b-a for a,b in zip(pos,pos[1:]))
        assert pos[-1]+2 <= size
        if gaps in last and pos[0]-last[gaps]<min(gaps):
            continue
        last[gaps]=pos[0]
        kept.append(pos)
    return kept


def editorial(rows, ends):
    """Yield all uncut runs and their validity. A corrupt member invalidates all."""
    sections = []
    old = None
    for j, (n, words) in enumerate(rows):
        key = words[:2]
        if sections and (key != old or n != rows[j-1][0]+1):
            if len(sections) >= 3:
                yield whole(sections, old)
            sections = []
        if valid(key):
            sections.append((ends[j]-len(words), words))
        old = key
    if len(sections) >= 3:
        yield whole(sections, old)


def whole(sections, key):
    for _, words in sections:
        if len(words) < 3 or key in zip(words[1:], words[2:]):
            return None
    return sections


def features(lengths, lines=None):
    """B, C, D, perfect, tied, shortest, longest, slot, min letters, max letters."""
    assert lengths
    counts = Counter(lengths)
    peak = max(counts.values())
    top = [n for n,v in counts.items() if v == peak]
    b = top[0] if len(top) == 1 else 0
    c = d = slot = lo = hi = 0
    if lines is not None and len(counts) == 1:
        cols = [(j+1, set(col)) for j, col in enumerate(zip(*lines)) if len(set(col)) > 1]
        if len(cols) == 1 and len(cols[0][1]) >= 3:
            slot, choices = cols[0]
            c = len(choices)
            sizes = list(map(len, choices))
            lo, hi = min(sizes), max(sizes)
            if lo == hi:
                d = lo
    return [b, c, d, int(len(counts)==1), int(not b), min(lengths), max(lengths), slot, lo, hi]


def point(rows, ends, k):
    j = bisect_right(ends, k)
    return rows[j][0], k+1 - (ends[j-1] if j else 0)


def alignment(plain, joined):
    out = []
    for (n,ws),(m,vs) in zip(plain, joined):
        assert n == m
        indices = []
        j = 0
        for v in vs:
            indices.append(j+1)
            t = ws[j]
            j += 1
            while len(t) < len(v):
                t += ws[j]
                j += 1
            assert t == v
        assert j == len(ws)
        out.append(indices)
    return out


def analyze(rows, tag, trials, emit, anchors=None):
    offsets, ends = keys(rows)
    longest={tuple(pos) for _,pos in candidates(offsets,400,True)}
    for scan, ceiling in zip(SCANS, (45,400,45,400,None)):
        if ceiling:
            raw = list(candidates(offsets, ceiling, scan in ("short","wide")))
            keep = distinct(raw, ends[-1] if ends else 0)
            cases = ((p, [y-x for x,y in zip(p,p[1:])], None) for p in keep)
        else:
            raw = list(editorial(rows, ends))
            keep = [block for block in raw if block is not None]
            cases = (([x for x,_ in v], [len(y) for _,y in v], [y for _,y in v]) for v in keep)
        tally = Counter()
        for pos, lengths, lines in cases:
            info = features(lengths, lines)
            stop = pos[-1]+(1 if ceiling else lengths[-1]-1)
            span = [pos[0]+1, stop+1, *point(rows, ends, pos[0]), *point(rows, ends, stop)]
            # Align the leading word to the *unjoined* paragraph as well.
            # A word formed by joining a detached conjunction begins at that conjunction.
            j = bisect_right(ends,pos[0])
            anchor = anchors[j][span[3]-1] if anchors is not None else span[3]
            cue = " ".join(rows[j][1][span[3]-1:span[3]+1])
            assert " " in cue
            sig = sha256(cue.encode()).hexdigest()[:24]
            support = max(Counter(lengths).values()) if info[0] else 0
            reliable = int(tuple(pos) in longest) if scan=="short" else -1
            emit([*tag, scan, *span, anchor, sig, support, reliable, len(pos), *info])
            tally["tied"] += info[4]
            tally["even"] += info[3]
            tally["slot"] += int(info[1] > 0)
            tally["same"] += int(info[2] > 0)
            tally["longest"] = max(tally["longest"], info[-1])
        trials([*tag, scan, len(raw), len(keep), tally["tied"], tally["even"], tally["slot"],
                tally["same"], tally["longest"]])


def conduct(base, path):
    path.mkdir(exist_ok=True)
    if any(path.iterdir()):
        raise ValueError("Use a fresh output directory")
    filenames = ("work.csv", "trials.csv", "chains.csv")
    seen = set()
    with (path / filenames[0]).open("w", encoding="utf8", newline="") as f, \
         (path / filenames[1]).open("w", encoding="utf8", newline="") as g, \
         (path / filenames[2]).open("w", encoding="utf8", newline="") as h:
        w, t, emit = [csv.writer(file,lineterminator="\n").writerow for file in (f,g,h)]
        w(WORK)
        t(TRIAL)
        emit(FIELDS)
        for panel, pin, family, paras in stream(base):
            assert (panel, pin) not in seen
            seen.add((panel, pin))
            plain = [(n,tuple(normalize(s).split())) for n,s in paras]
            for spelling in SPELLINGS:
                rows = plain if spelling == "fold" else [(n,attach(ws)) for n,ws in plain]
                tag = [panel, pin, family, spelling]
                w([*tag,len(rows),sum(len(ws) for n,ws in rows),TAGS.get(pin,"")])
                analyze(rows, tag, t, emit, alignment(plain,rows) if spelling=='attach' else None)
    seals = [(name,digest(path/name)) for name in filenames]
    write(path/"five-checksums.csv", ["file","sha256"], seals)
    print("Work records", len(seen), "files", seals)

def examples(lines, joined=False, gap=None):
    rows = [(n + (1 if gap and n>=gap else 0), tuple(normalize(l).split())) for n,l in enumerate(lines,1)]
    if joined:
        rows = [(n,attach(v)) for n,v in rows]
    items = []
    control = []
    analyze(rows, ["BB","p","g","attach" if joined else "fold"], control.append, items.append)
    return [dict(zip(FIELDS,v)) for v in items], [dict(zip(TRIAL,v)) for v in control]


def choose(items, scan="paragraph"):
    return [r for r in items if r["scan"]==scan]


def test():
    assert alignment([(2,("و","هو","يا","ف","و","رب"))], [(2,("وهو","يا","فورب"))])==[[1,3,4]]
    assert len(OPENERS)==len(RANK) and all(normalize(t)==t for t in RANK)
    a = ["قل هو الله "+v+" الان" for v in ("حسن","علم","عدل","حسن","حسن")]
    items,counts = examples(a)
    assert len(items)==7 and all(r["A"]==5 and r["B"]==5 and r["even"]==1 for r in items if r["word"]==1)
    assert all(r["slot"]==0 for r in items[:-1])
    r, = choose(items)
    assert (r["slot"],r["C"],r["D"],r["end_paragraph"],r["end_word"])==(4,3,3,5,5)
    assert counts[2]["candidates"]>=3 and counts[2]["kept"]==2
    m,_ = examples(a[:2]+["قل هو الله علم الغيب"])
    assert choose(m)[0]["C"]==0
    m,_ = examples(a[:2]+["قل هو الله عدلا الان"])
    assert (m[-1]["C"], m[-1]["D"], m[-1]["min_letters"], m[-1]["max_letters"])==(3,0,3,4)
    for tail in ("قل هو","قل هو هذا قل هو اخر","قل هو قل هو"):
        m,c = examples(a+[tail])
        assert not choose(m) and c[-1]["candidates"]==1
    m,c = examples(a[:3],gap=3)
    assert not choose(m) and c[-1]["candidates"]==0
    m,c = examples(a+["قل هو من السماء"])
    assert m[-1]["A"]==6 and not m[-1]["even"] and m[-1]["B"]==5
    assert choose(m,"short")[0]["even"]
    s,_ = examples(["قل هو و في كل"]*3,True)
    assert s[-1]["B"]==4
    for width in (3,5,9,19,45,46,95,361,400,401):
        row = "قل هو"+" ك"*(width-2)
        m,_ = examples([row]*3)
        for scan,t in zip(SCANS,(45,400,45,400,999)):
            u = choose(m,scan)
            assert len(u)==int(width<=t)
            if u:
                assert u[0]["B"]==width and u[0]["A"]==3
    assert not examples(["و ف ك"]*6)[0]
    assert not choose(examples(["قل","ربك في دار"]*5)[0],"short")
    assert not examples([])[0]
    assert features([4,8,9,4,8])[:5]==[0,0,0,0,1]
    assert list(candidates({("قل","هو"):[1,2,6,10,12,56,60,107,113]},45,True))[0][1]==[2,6,10]
    n,_=examples(["قل هو ر"]*19)
    assert choose(n)[0]["A"]==19 and choose(n)[0]["B"]==3 and not choose(n)[0]["C"]
    f = ["اللهم اني س س س لا اله س س س س س لا اله س س س س س"]*5
    r,_=examples(f)
    hit=choose(r,"short")
    assert sorted((a["A"],a["B"]) for a in hit)==[(5,19),(10,7)]
    f = ["قل ما"+" س"*10]*19
    f[4]="قل ما و"+" س"*43
    for j,hits in enumerate(([5,14],[19])):
        got,_=examples(f,j)
        hit=choose(got,"short")
        assert [a["A"] for a in hit]==hits and all(a["identical_max"]==j for a in hit)
    a = ["اللهم اني"+" ك"*17]*5
    b = ["يا رب"+" ك"*3]*19
    for f,dim in ((a,(5,19)),(b,(19,5))):
        r,_ = examples(f)
        assert [(t["A"],t["B"]) for t in choose(r)]==[dim]
    f = ["هو "+t+" عزيز" for t in ("قوي","حكيم","مقتدر")]
    assert not examples(f)[0]  # one-word opening is explicitly out of scope
    print("Continuous and editorial synthetic tests passed")


if __name__ == "__main__":
    test()
    if len(sys.argv)==3:
        conduct(*map(Path,sys.argv[1:]))
    elif len(sys.argv)!=1:
        raise SystemExit("Use python3 -B five_numbers.py [SOURCE NEW_OUTPUT]")
