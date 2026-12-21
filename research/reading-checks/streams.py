"""Mechanical searches specified in stream-plan.md. Neither filter is a parser."""
from collections import Counter
import csv
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from mirrors import HERE, inv

ALPHABET = 'ابتثجحخدذرزسشصضطظعغفقكلمنهوي'
SPELLINGS = 'الف با تا ثا جيم حا خا دال ذال را زاي سين شين صاد ضاد طا ظا عين غين فا قاف كاف لام ميم نون ها واو يا'
NAMES = {}
for letter, spelling in zip(ALPHABET, SPELLINGS.split(), strict=True):
    variants = [spelling]
    if len(spelling) == 2 and spelling.endswith('ا'):
        variants += [spelling+'ء']
    if letter == 'ز':
        variants += ['زا','زاء']
    for name in variants:
        for tail in ('','ه'):
            key = 'ب'+name+tail
            assert key not in NAMES
            NAMES[key] = letter

TARGETS = ('رحمنرحيم','امنعاقدس','رحمنحيم')


def streams(words):
    # Record the index of each token FOLLOWING a marker.
    waw = [i+1 for i,w in enumerate(words[:-1]) if w == 'و']
    then = [i+1 for i,w in enumerate(words[:-1]) if w == 'ثم']
    signs = [i for i in then if words[i] in NAMES]
    prefixes = []
    for j in range(len(waw)-5):
        first, last = waw[j], waw[j+5]
        if first < 3:
            continue
        if ''.join(words[k][0] for k in waw[j:j+6]) != 'سمالله':
            continue
        starts = [x for x in [first-3,first-2] if words[x].startswith('ب') and last-x < 100]
        if starts:
            prefixes.append((starts[0],waw[j:j+6],waw[j+6:j+7],starts))
    stretches = []
    for j, first in enumerate(signs):
        for target in TARGETS:
            span = []
            for k, c in zip(signs[j:j+len(target)],target):
                if k-first >= 500 or NAMES[words[k]] != c:
                    break
                span.append(k)
            if span:
                stretches.append((target,span))
    return waw, then, signs, prefixes, stretches


def selftest():
    words = 'بذرة البسملة و س و م و ا و ل و ل و ه و ش ثم برا ثم بحا ثم بميم ثم بنونه ثم بانبساط ثم بحاء ثم بياء ثم بميم'.split()
    _, then, signs, pref, hits = streams(words)
    assert len(then)==8 and len(signs)==7 and len(pref)==1
    assert [x for x,h in hits if len(h)==len(x)]==[TARGETS[-1]]
    assert not streams(words[:6]+['و','ق']+words[6:])[3]
    for extra in (['ثم','بسين'],['ك']*500):
        assert not any(len(x)==len(h) for x,h in streams(words[:-2]+extra+words[-2:])[4])
    assert not streams('ثم برا ثم بحا'.split())[3]


def run(folder):
    stats = {family:Counter() for family in ['BB','BH']}
    rows, detail = [], []
    for pin,_,b in sorted(inv.records(folder), key=lambda x:x[0]):
        counts = stats[pin[:2]]
        counts['works'] += 1
        words, places = [], []
        for p,t in enumerate(inv.paragraphs(b),1):
            for n,w in enumerate(inv.normalize(t).split(),1):
                words.append(w)
                places.append(f'{p}.{n}')

        def show(inds):
            return ' '.join(f'{places[k]}={words[k]}' for k in inds)

        waw, then, signs, prefixes, stretches = streams(words)
        counts['words'] += len(words)
        counts['waw'] += len(waw)
        counts['then'] += len(then)
        counts['letter_candidates'] += len(signs)
        counts['prefix'] += len(prefixes)
        for first,span,nxt,starts in prefixes:
            rows.append([pin,'conjunction','بسمالله',7,span[-1]-first+1,show(starts),show(span),show(nxt)])
        for target,h in stretches:
            counts[(target,len(h))] += 1
            if len(h) >= 3:
                rows.append([pin,'letters',target,len(h),h[-1]-h[0]+1,'',show(h),
                             show([k for k in then if h[0]<k<h[-1] and k not in h])])
            if len(h) == len(target):
                for first,span,_,_ in prefixes:
                    if span[-1]<h[0] and h[-1]-first<500:
                        counts['joint '+target] += 1
                        rows.append([pin,'both',target,len(h),h[-1]-first+1,show([first]),show(h),
                                     show([k for k in then if first<k<h[-1] and k not in h])])
        if pin=='BB00041':
            for k in sorted(waw+then):
                if 54 <= int(places[k].split('.')[0]) <= 60:
                    detail.append([pin,places[k],words[k-1],words[k],words[k][0],
                                   NAMES.get(words[k],'') if k in then else ''])
    for name, header, data in [('matches','PIN type target length span_words alternate_or_start selected next_or_omitted',rows),
                               ('markers','PIN paragraph.token marker following initial letter_after_then',detail)]:
        with (HERE/(name+'.csv')).open('w', encoding='utf-8', newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(data)
    for family, counts in stats.items():
        print(family, counts)


if __name__=='__main__':
    selftest()
    run(Path(sys.argv[1]))
