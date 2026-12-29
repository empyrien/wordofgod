"""Compare material between refrains and score two observed orders of the Persian poem.

python3 -B poems.py PREPARED_INVENTORY PRIVATE_SCAN EXTRA OUTPUT
No manuscript images or transcriptions are written to OUTPUT.
"""
from hashlib import sha256
import importlib.util
from itertools import combinations
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

from gather_sites import letters, paras, read, write

HERE = Path(__file__).resolve().parent
CHECK = {
    'call': '0564e8c62eb59ad3424ff176f66f96df230188ba97264d8f639dc3e3ea2b7432',
    'days': 'c2dcec44182009585ca4a2bb029ee811be874cf6284d36353330e7d0cf0501dd'
}


def book(extra, name, title, heading_count, n):
    data = (extra / (name + '.xhtml')).read_bytes()
    if sha256(data).hexdigest() != CHECK[name]:
        raise SystemExit('Check edition of ' + name)
    root = ET.fromstring(data)
    node, = [p for p in root.iter() if len(p) == heading_count + n
             and title in letters(''.join(p[0].itertext()))]
    return [' '.join(part[1].itertext()) for part in node[heading_count:]]


def cost(a, b):
    """Unnormalized insertion / deletion / substitution count."""
    prev = list(range(len(b)+1))
    for i, c in enumerate(a, 1):
        curr = [i]
        for j, d in enumerate(b, 1):
            curr.append(min(curr[-1]+1, prev[j]+1, prev[j-1]+int(c != d)))
        prev = curr
    return prev[-1]


def match(target, source, fixed):
    # Exhaust all order-preserving mappings of the shorter string of units.
    # No lexical edit penalty for skipping a complete unit in target.
    n = len(target)
    m = len(source)
    assert n >= m >= 1
    matrix = [[cost(a, target[i+j]) for j in range(n-m+1)] for i, a in enumerate(source)]
    ranked = []
    for skip in combinations(range(1 if fixed else 0, n-int(fixed)), n-m):
        keep = [i for i in range(n) if i not in skip]
        total = sum(matrix[i][v-i] for i,v in enumerate(keep))
        ranked.append((total, skip, keep))
    ranked.sort()
    best, skip, keep = ranked[0]
    return dict(omitted_indices=skip, letter_edits=best,
                mappings=len(ranked), next_best_edits=ranked[1][0],
                ties=sum(z[0] == best for z in ranked)), keep


def split_readings(s):
    # Two spelling variants in the companion transcript. Keep the raw versions
    # in the counts, including the repeated line. Deduplicate only in analysis.
    raw = letters(s)
    units = re.split('[فن]يابم?شري', raw)
    repeats = [i for i in range(1, len(units)) if cost(units[i-1], units[i]) <= 1]
    return dict(strict=raw.count('فيابشري'), raw=len(units)-1,
                consecutive_duplicates=repeats, retained=len(units)-1-len(repeats)), [
                    row for i,row in enumerate(units) if i not in repeats]


def direct(first, second):
    """Give this step two transcriptions only. Retrospective, not blinded."""
    a, x = split_readings(first)
    b, y = split_readings(second)
    grid = [[cost(s,t)/max(len(s),len(t)) for t in y] for s in x]
    mapping = {}
    for limit in (.2,.25,.3,1/3,.4,.5):
        pairs = [(i,j) for i,row in enumerate(grid) for j,z in enumerate(row)
                 if z <= limit and row.count(z) == 1 and z == min(row)
                 and z == min(d[j] for d in grid) and sum(d[j]==z for d in grid)==1]
        assert all(i<k and j<l for (i,j),(k,l) in zip(pairs,pairs[1:]))
        mapping[str(limit)] = dict(
            matches=len(pairs), union=len(x)+len(y)-len(pairs),
            inventory_only=sorted(set(range(len(x)))-{i for i,j in pairs}),
            typed36_only=sorted(set(range(len(y)))-{j for i,j in pairs}))
        if limit == .3:
            placed = [(i,j) for i,j in pairs]
    assert placed[0] == (0,0) and placed[-1] == (len(x)-1,len(y)-1)
    # Refuse to invent an interleaving between two unmatched blocks.
    rows = [(0,0)]
    for (i,j),(k,l) in zip(placed,placed[1:]):
        if k>i+1 and l>j+1:
            raise ValueError('Two-sided gap without a fixed order')
        rows.extend((t,'') for t in range(i+1,k))
        rows.extend(('',t) for t in range(j+1,l))
        rows.append((k,l))
    return dict(inventory=a, typed36=b, by_threshold=mapping), rows, x, y


def refrain(s):
    return re.split('فيابشري', letters(s))


def fit(days, inventory, hand, out):
    # Each interior interval starts just after bushra in stanza i and ends
    # immediately before fa-ya bushra in i+1. The two tails are protected.
    first = ' '.join(inventory[1:33])
    second = (hand[6677] + hand[6699]).split('ثم اشار بطرفه')[0]
    answer, pairs, a, b = direct(first, second)
    # Only now compare the alignments with the complete published text.
    target = refrain(' '.join(days[:34]))
    assert all(letters(q).count('فيابشري') == int(i <= 34) for i,q in enumerate(days, 1))
    assert all(letters(q).count('فيابشري') == int(2 <= i <= 33) for i,q in enumerate(inventory, 1))
    assert len(pairs) == len(target)
    results = {'two_sources_only':answer}
    rows = [dict(after=i, before=i+1 if i < 34 else '', letters=len(segment))
            for i,segment in enumerate(target)]
    for column,(name,source) in enumerate([('inventory',a),('typed36',b)]):
        m, keep = match(target, source, True)
        m['unfixed'] = match(target, source, False)[0]
        m['confirmed_coordinates'] = sum(pairs[j][column] == i for i,j in enumerate(keep))
        results[name] = m
        for i,j in enumerate(keep):
            rows[j][name] = i
            rows[j][name+'_edits'] = cost(target[j],source[i])
    results['official_intervals_including_ends'] = len(target)
    write(out/'refrains.csv', 'after before letters inventory inventory_edits typed36 typed36_edits', rows)
    return results


def calendar_test(couplets, a, b, out):
    spec = importlib.util.spec_from_file_location("poem_calendar", HERE.parent / "calendar-poem/check.py")
    calendar = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(calendar)
    # Readings keyed to the photographed pages, with the second half of
    # no. 9 in 36 joined to its own first half. The damaged spot is left as typed.
    std30 = [i for i in range(1,21) if i != 5]
    std36 = [i for i in std30 if i != 9] + [9]
    lines30 = [2193, *range(2196,2208), *range(2210,2216)]
    lines36 = [*range(6628,6639), *range(6647,6655)]
    hands = {'30': (std30,lines30,[a[i] for i in lines30]),
             '36': (std36,lines36,[b[i] for i in lines36[:-1]]+[' '.join(b[6654:6656])])}
    rows, results = [], {}
    assert calendar.test([calendar.words(n) for n in calendar.NAMES])['hits'] == 19
    for name,(order,lines,hand) in hands.items():
        assert len(order) == len(lines) == len(hand) == 19
        for j,(i,line,s) in enumerate(zip(order,lines,hand),1):
            ranked = sorted((cost(letters(row),letters(s)),k) for k,row in enumerate(couplets,1))
            rows.append(dict(volume=name,position=j,typed_paragraph=line,official=i,
                             nearest=ranked[0][1],edits=ranked[0][0],second_edits=ranked[1][0]))
        for version,seq in [('typed',hand),('constant_text',[couplets[i-1] for i in order])]:
            results[name+'_'+version] = calendar.test(list(map(calendar.words,seq)))
    write(out/'verses.csv', 'volume position typed_paragraph official nearest edits second_edits', rows)
    return results


def main(raw, private, extra, out):
    out.mkdir(parents=True,exist_ok=True)
    docs = {r['witness']: Path(r['docx']) for r in read(private/'prep/witness-manifest.tsv')}
    a, b = [paras(docs[x]) for x in ('30','36')]
    inventory = [' '.join(s.split()[2:]) for s in (raw/'forms.tsv').open()
                 if s.startswith('BH00729\t')]
    assert len(inventory) == 40
    days = book(extra,'days','غلامالخلد',2,41)
    call = book(extra,'call','رشحعما',1,20)
    results = {'letters_between_refrains':fit(days,inventory,b,out),
               'calendar':calendar_test(call,a,b,out)}
    (out/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')


if __name__ == '__main__':
    main(*map(Path,sys.argv[1:]))
