"""Audit the Friday instruction against the pinned Quran and the PI originals."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'quotation-windows'))
from windows import quran, tokens, records, paragraphs, GROUP, QHASH

ABC = 'ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
VAL = dict(zip(ABC, [i * n for n in (1, 10, 100) for i in range(1, 10)] + [1000]))
VAL.update(ء=1, ئ=10, ؤ=6, ة=5)
TABLES = {'carrier': VAL, 'one': dict(VAL, ئ=1, ؤ=1), 'omit': dict(VAL, ئ=0, ؤ=0, ء=0)}
REPORT_EXTRA = {(3, 62), (5, 73), (38, 65)}
REPORT_MISSING = {(39, 6), (40, 3), (47, 19)}


def ab(w, mode='carrier'):
    return sum(TABLES[mode][c] for c in w if not c.isspace())


def ref(k):
    return '%d.%d' % k


def tahlil(v, broad=False):
    for i in range(len(v) - 3):
        if (v[i] in ('لا', 'ولا', 'فلا') or (broad and v[i] == 'من')) and v[i+1:i+3] == ['اله', 'الا']:
            yield i


def succession(q):
    allrows = [(k, i) for k, v in q.items() for i in tahlil(v)]
    first = list(dict.fromkeys(k for k, _ in allrows))
    ho = [(k, i) for k, i in allrows if q[k][i+3] == 'هو']
    # Compare the reported selections, counting Q 3.18 twice.
    data = []
    for k, v in q.items():
        for i in tahlil(v, True):
            data.append(dict(ref=ref(k), start=i+1, following=v[i+3], literal=v[i]!='من',
                             pronoun=v[i]!='من' and v[i+3] in ('هو', 'انت', 'انا'),
                             distinct_no_allah=v[i]!='من' and v[i+3]!='الله' and i==next(tahlil(v, True)),
                             report=k not in REPORT_MISSING, bracket=k==(27,26)))
    assert {k for k, v in q.items() for i in tahlil(v, True) if v[i]=='من'} == REPORT_EXTRA
    # Record all competing word values. A prefixed conjunction stripped is an alternative.
    words = [(j+1, w, w) for j, w in enumerate(q[57,13])]
    words += [(j, w, w[1:]) for j, w, _ in words if w.startswith(('ف','و')) and len(w)>1]
    wanted = {ab(w) for j, orig, w in words}
    pairs = {}
    for tag, it in [('adjacent',zip(first,first[1:])), ('ordered',combinations(first, 2))]:
        hits = defaultdict(list)
        for a,b in it:
            n = ab(q[a][0]+q[b][0])
            if n in wanted:
                hits[n].append([ref(a),ref(b)])
        pairs[tag] = {str(n):v for n,v in hits.items()}
    c = Counter()
    canon = Counter()
    for k, v in q.items():
        n = ab(v[0])
        for w in wanted:
            canon[w] += c[w-n]
        c[n] += 1
    byword = [dict(pos=i, written=w, tested=x, value=ab(x), any_verse_pair=canon[ab(x)]) for i,w,x in words]
    sums = {}
    for label in ['literal','pronoun','distinct_no_allah','report','report_literal','unbracketed_report']:
        rows = [r for r in data if (r['report'] and r['literal'] if label=='report_literal' else
                                   r['report'] and not r['bracket'] if label=='unbracketed_report' else r[label])]
        sums[label] = dict(occurrences=len(rows), verses=len({r['ref'] for r in rows}),
                           chapters=len({r['ref'].split('.')[0] for r in rows}),
                           endings=dict(Counter(r['following'] for r in rows)))
    return dict(totals=sums, rows=data, pairs=pairs, words=byword), ho


def numeric(q, words, mode):
    val = lambda w: ab(w,mode)
    vs = {k:val(''.join(v)) for k,v in q.items()}
    chapters = Counter()
    for (s,v),n in vs.items():
        chapters[s] += n
    with_b = [s for s,n in chapters.items() if n+(0 if s in (1,9) else 786)==1002]
    spans, tested = [], 0
    for s in chapters:
        seq = [v for (j,v) in vs if j==s]
        tested += len(seq)*(len(seq)+1)//2
        for a in seq:
            x = 0
            for b in range(a,len(seq)+1):
                x += vs[s,b]
                if x == 1002:
                    spans.append([s,a,b])
                if x>=1002:
                    break
    qs = [vs[50,1],vs[68,1]]
    tgt = 'تبارك اسم ربك ذي الجلال والاكرام'
    T = dict(pinned=vs[55,78], expanded_ya=val(tgt), expanded_waw=val(tgt.replace('ذي','ذو')),
             pinned_waw=vs[55,78]-4)
    chain = val('اللهم افعل بي ما انت اهله')
    assert chain==832 and val('امين امين')==202
    results = []
    for amen in (202,204):
        for r in (6,14,16):
            x = chapters[112] + chain + amen + r
            results.append(dict(amen=amen, extra=r, total=x, including_q_n=x+sum(qs),
                                q_n_with_extra=sum(qs)+r, match=[ref(k) for k,n in vs.items() if n==x]))
    match = {str(n):[ref(k) for k,x in vs.items() if x==n] for n in set(T.values()) | {sum(qs)+chain}}
    # Each suffix ends exactly at the nominated predicate in the cited wording.
    stops = 'اللهم اني اسالك من سلطانك بادومه وكل سلطانك دائم'.split()
    return dict(chapter_sums=[chapters[i] for i in range(1,115)],
                chapter_hits={str(x['pos'])+' '+x['tested']:[s for s,n in chapters.items() if n==val(x['tested'])]
                              for x in words if val(x['tested']) in chapters.values()},
                verses112=[vs[112,i] for i in range(1,5)], with_basmala=with_b, ranges=spans,
                ranges_considered=tested, totals=T, q_n=qs, q_n_plus_formula=sum(qs)+chain,
                verse_hits=match, attempts=results,
                dawn_suffix_plus_one=[val(''.join(stops[-i:]))+1 for i in range(1,len(stops)+1)],
                dawn_label_plus_one=val('السلطان الدائم')+1, alif_to_nun=val(ABC[:ABC.index('ن')+1]),
                labels={w:val(w) for w in ['ضرب','فضرب','طرب','بسور','الله','رب','سنه','السلطان','الدائم']})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('quran', type=Path)
    parser.add_argument('--collection', type=Path)
    parser.add_argument('--write', action='store_true')
    args=parser.parse_args()
    q=quran(args.quran)
    data, ho=succession(q)
    stats={m:numeric(q,data['words'],m) for m in TABLES}
    result={'values.json': dict(quran=QHASH, tahlil=data, numeric=stats)}
    if args.collection:
        from transfer import compare
        result['transfer.json']=compare(args.collection, q, ho, stats['carrier']['chapter_sums'])
    for name, obj in result.items():
        s=json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True)+'\n'
        p=HERE/name
        if args.write:
            p.write_text(s,encoding='utf8')
        if p.read_text(encoding='utf8')!=s:
            raise ValueError(f'{p} differs from recomputation')
        print(name,sha256(s.encode()).hexdigest())


if __name__=='__main__':
    main()
