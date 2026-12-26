"""Second pass: rare flank strings, corpus novelty, repeats and supporting copies.
Inputs and output contain encoded forms or coordinates; output does not contain forms.
"""
import argparse
from collections import defaultdict
import csv
from itertools import accumulate
from pathlib import Path


def read(path):
    for line in Path(path).open():
        identity, family, content = line.rstrip('\n').split('\t', 2)
        words = content.split()
        if words:
            yield identity, family, ''.join(words), list(accumulate(map(len, words), initial=0))


def edit_substring(pattern, text):
    # Myers bit-vector edit distance to any substring, including free leading context.
    # It returns cost only. The supplied target is already narrowed by an exact seed.
    m = len(pattern)
    if not m:
        return 0
    equality = defaultdict(int)
    for i, char in enumerate(pattern):
        equality[char] |= 1 << i
    high = 1 << (m - 1)
    mask = (1 << m) - 1
    positive, negative, score, best = mask, 0, m, m
    for char in text:
        eq = equality[char]
        xv = eq | negative
        xh = (((eq & positive) + positive) ^ positive) | eq
        ph = negative | ~(xh | positive)
        mh = positive & xh
        score += bool(ph & high) - bool(mh & high)
        ph <<= 1
        mh <<= 1
        positive = (mh | ~(xv | ph)) & mask
        negative = ph & xv
        best = min(score, best)
        if best == 0:
            return 0
    return best


def longest(b):
    return max(map(len, bytes(b).split(b'\1')), default=0)


def review(records, witnesses, leads, out):
    rows = list(csv.DictReader(Path(leads).open(), delimiter='\t'))
    if not rows:
        Path(out).write_text('record\tstatus\n')
        return
    for row in rows:
        for k in row.keys() - {'record', 'family', 'witness'}:
            row[k] = int(row[k])
    qids = {r['record'] for r in rows}
    wids = {r['witness'] for r in rows}
    qmap = {p:t for p,_,t,b in read(records) if p in qids}
    wmap = {p:(t,b) for p,_,t,b in read(witnesses) if p in wids}
    anchors = defaultdict(set)
    row_anchors = []
    queries = []
    for i,row in enumerate(rows):
        q = qmap[row['record']]
        left = q[max(0,row['q1_min']-100):row['q1_min']]
        right = q[row['q2_max']:row['q2_max']+100]
        text,b = wmap[row['witness']]
        overlap_left = text[max(0,row['t1_min']-140):row['t1_min']]
        overlap_right = text[row['t2_max']:row['t2_max']+140]
        sets = [{flank[k:k+18] for k in range(len(flank)-17) if flank[k:k+18] in target}
                for flank,target in ((left,overlap_left),(right,overlap_right))]
        row_anchors.append(sets)
        for keys in sets:
            for key in keys:
                anchors[key]
        lo,hi = row['core_word_begin'],row['core_word_end']
        row['core_words'] = max(0,hi-lo)
        for j in range(lo,hi-11):
            queries.append((i,j-lo,text[b[j]:b[j+12]]))
    covered = [{k:bytearray(r['core_words']) for k in ('record_exact','record_fuzzy','same_volume','other_volume')} for r in rows]
    references = [defaultdict(set) for _ in rows]
    # Deduplicate the same proposed text across alternate anchors/record identities.
    distinct = defaultdict(list)
    for i,j,q in queries:
        distinct[q].append((i,j))
    patterns = list(distinct)
    seed_index = defaultdict(list)
    short = []
    width = 10
    for k,q in enumerate(patterns):
        if len(q)<width:
            short.append(k)
        for at in range(0,len(q)-width+1,2):
            seed_index[q[at:at+width]].append((k,at))
        if len(q)>=width and (len(q)-width)%2:
            seed_index[q[-width:]].append((k,len(q)-width))
    for source_path,is_record in ((records,True),(witnesses,False)):
        for pin,family,text,_ in read(source_path):
            if is_record:
                for at in range(len(text)-17):
                    key=text[at:at+18]
                    if key in anchors and len(anchors[key])<=3:
                        anchors[key].add(family)
            seen = set()
            for at in range(len(text)-width+1):
                for k,offset in seed_index.get(text[at:at+width],()):
                    pattern = patterns[k]
                    start = at-offset
                    # Group starts within four letters to avoid retesting the same candidate location.
                    mark = (k,start//4)
                    if mark in seen:
                        continue
                    seen.add(mark)
                    budget = len(pattern)*15//100
                    lo=max(0,start-budget-3);hi=min(len(text),start+len(pattern)+budget+3)
                    region=text[lo:hi]
                    exact=pattern in region
                    if not exact and edit_substring(pattern,region)>budget:
                        continue
                    for i,j in distinct[pattern]:
                        row=rows[i]
                        if not is_record and pin==row['witness'] and lo<row['t2_max'] and hi>row['t1_min']:
                            continue
                        panel=('record_exact' if exact else 'record_fuzzy') if is_record else ('same_volume' if pin==row['witness'] else 'other_volume')
                        covered[i][panel][j:j+12]=b'\1'*12
                        if panel=='record_exact':covered[i]['record_fuzzy'][j:j+12]=b'\1'*12
                        references[i][panel].add(pin)
            for k in short:
                pattern=patterns[k]
                if pattern not in text:continue
                for i,j in distinct[pattern]:
                    if not is_record and pin==rows[i]['witness']:continue
                    panel='record_exact' if is_record else 'other_volume'
                    covered[i][panel][j:j+12]=b'\1'*12
                    if is_record:covered[i]['record_fuzzy'][j:j+12]=b'\1'*12
                    references[i][panel].add(pin)
    # Family-ambiguity flag for substantially overlapping physical leads.
    for i,r in enumerate(rows):
        conflicts=set()
        for s in rows:
            if r['witness']!=s['witness'] or r['family']==s['family']:continue
            overlap=min(r['union_word_end'],s['union_word_end'])-max(r['union_word_begin'],s['union_word_begin'])
            shorter=min(r['union_word_end']-r['union_word_begin'],s['union_word_end']-s['union_word_begin'])
            if overlap*2>=shorter:conflicts.add(s['family'])
        sets=row_anchors[i]
        rare=[min((len(anchors[k]) for k in ss if anchors[k]),default=99) for ss in sets]
        r['left_exact18_min_families'],r['right_exact18_min_families']=rare
        r['rival_families']='|'.join(sorted(conflicts))
        for panel,flags in covered[i].items():
            r[panel+'_covered']=sum(flags)
            r[panel+'_refs']='|'.join(sorted(references[i][panel]))
        r['longest_corpus_uncovered']=longest(covered[i]['record_fuzzy'])
        r['review_priority']=int(r['core_words']>=12 and r['min_net']>=12 and max(rare)<=3 and not conflicts and r['longest_corpus_uncovered']>=12 and r['same_volume_covered']<12)
    with Path(out).open('w') as f:
        w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n')
        w.writeheader();w.writerows(rows)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('records');parser.add_argument('witnesses');parser.add_argument('leads');parser.add_argument('out');a=parser.parse_args()
    review(a.records,a.witnesses,a.leads,a.out)
