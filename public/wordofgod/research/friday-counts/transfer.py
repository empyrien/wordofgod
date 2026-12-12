"""Screen for teaching parallels and test next-in-order continuations."""
from collections import Counter, defaultdict
import re

from counts import GROUP, paragraphs, records, ref, tahlil, tokens

CUES = ('عدد اعداد حساب احسب ابجد ابجدي بحساب حروف حرف ضرب عددا بحسب مقدار معادل مطابق '
        'تعداد شمار ارقام تساوي يساوي يعادل تعادل').split()
CUES = set(CUES) | {p+x for p in ('ال','في','ب','و','ف','بعد','بال','وال') for x in CUES}
WALL = {'wall':'بينهم بسور', 'wall verb':'ضرب بينهم بسور', 'wall noun':'بسور',
        'passive':'يضرب بالسور', 'short chapter':'سورة التوحيد', 'chapter title':'سورة الاخلاص',
        'incipit':'قل هو الله احد', 'chapter Persian':'سوره توحيد','title Persian':'سوره اخلاص'}
PHRASES = {**WALL, 'wall reading':'الله رب', 'first tail':'وعلي الله فليتوكل المؤمنون',
           'second tail':'فاتخذه وكيلا', 'junction':'الله لا اله الا هو فاتخذه وكيلا',
           'full':'الله لا اله الا هو وعلي الله فليتوكل المؤمنون رب المشرق والمغرب لا اله الا هو فاتخذه وكيلا',
           'Moses':'مكلم موسي من الشجرة', 'uncovered':'ظاهر مكشوف', 'described':'معاين موصوف',
           'two gulfs':'خطبة الطتنجية','Ghadir':'خطبة الغدير', 'Arafa':'يوم عرفة',
           'Arafa h':'يوم عرفه','prayer light':'دعاء النور', 'prayer dawn':'دعاء السحر',
           'sultan':'السلطان الدائم', 'amin pair':'امين امين', 'prayer end':'اللهم افعل بي ما انت اهله',
           'Tens':'دعاء العشرات','number of ضرب':'عدد ضرب','number of wall':'عدد بسور'}
PATTERNS = {k:re.compile(r'(?<!\S)[وف]?'+s+r'(?!\S)') for k,s in PHRASES.items()}
LEAD = re.compile(r'(بسور|سور[هة] ال|سوره |يضرب|قل هو الله|بينهم بسور|الله رب|فليتوكل|فاتخذه|مكلم موسي|'
                  r'ظاهر مكشوف|معاين موصوف|خطبة ال|يوم عرف|دعاء ال|السلطان الدائم|امين امين|اللهم افعل|عدد ضرب)')
DIGITS = re.compile(r'\d+')


def loc(k, n, start):
    return f'{k}.{n}.{start+1}'


def try_order(q, ho, attempts):
    ans = [tuple(q[k][j+4:j+6]) for k,j in ho]
    assert all(len(t)==2 for t in ans)
    main = Counter(ans)
    most = min(t for t in main if main[t]==max(main.values()))
    rows = []
    used = set()
    for pin,n,a,b,one,two in sorted(attempts):
        if main[one]!=1:
            continue
        i = ans.index(one)
        if i==len(ans)-1:
            continue
        key = GROUP[pin],i
        rows.append(dict(source=loc(pin,n,a), second=b+1, family=key[0], keep=key not in used,
                         origin=ref(ho[i][0]), index=i+1, guess=ref(ho[i+1][0]),
                         observed=' '.join(two), right=ans[i+1]==two, copy=one==two, mode=most==two,
                         back=ans[i-1]==two,
                         shifts=[d for d in range(1,len(ans)) if ans[(i+d)%len(ans)]==two]))
        used.add(key)
    kept = [r for r in rows if r['keep']]
    return dict(raw=len(attempts), unique_first=sum(main[x[-2]]==1 for x in attempts),
                eligible=len(rows), first=len(kept), answer_mode=' '.join(most),
                mode_ties=[' '.join(t) for t in main if main[t]==main[most]],
                scores={k:sum(r[k] for r in kept) for k in ('right','copy','mode','back')},
                shift=[sum(i in r['shifts'] for r in kept) for i in range(1,len(ans))], trials=rows)


def compare(folder, q, ho, sums):
    out = {}
    attempts = defaultdict(list)
    for author in ('BB','BH'):
        out[author] = dict(records=0, paragraphs=0, terms={x:0 for x in PATTERNS}, locations=defaultdict(list),
                           numeral_count=0, chapter_digits=[], windows=[], formulas=0, repeated=0)
    lookup = {n:k for k,n in enumerate(sums,1)}
    assert len(lookup)==114
    for pin,meta,raw in records(folder):
        au=pin[:2]
        d=out[au]
        d['records']+=1
        for n,text in enumerate(paragraphs(raw),1):
            d['paragraphs']+=1
            t=tokens(text)
            joined=' '.join(t)
            if 'اله الا هو' in joined and pin!='BB00289':
                occ=[j for j in tahlil(t) if t[j+3]=='هو']
                d['formulas']+=len(occ)
                d['repeated']+=len(occ)>=2
                for a,b in zip(occ,occ[1:]):
                    if a+6<=b and b+6<=len(t):
                        attempts[au].append((pin,n,a,b,tuple(t[a+4:a+6]),tuple(t[b+4:b+6])))
            if LEAD.search(joined):
                for label,pattern in PATTERNS.items():
                    for m in pattern.finditer(joined):
                        a=joined.count(' ',0,m.start())
                        b=a+len(m[0].split())
                        d['terms'][label]+=1
                        if label not in ('wall reading','amin pair'):
                            d['locations'][label].append(loc(pin,n,a))
                        if label in WALL:
                            window=t[max(0,a-20):a]+t[b:b+20]
                            clues=sorted(CUES.intersection(window))
                            names='الله' in window and 'رب' in window
                            if clues or names:
                                d['windows'].append(dict(at=loc(pin,n,a), phrase=label, cues=clues, names=names))
            for m in DIGITS.finditer(text):
                d['numeral_count']+=1
                if int(m[0]) in lookup:
                    context=tokens(text[:m.start()])[-20:]+tokens(text[m.end():])[:20]
                    d['chapter_digits'].append(dict(pin=pin, paragraph=n, character=m.start()+1,
                                                    number=int(m[0]), chapter=lookup[int(m[0])],
                                                    cues=sorted(CUES.intersection(context)),
                                                    sura=any(w.endswith(('سورة','سوره')) for w in context)))
    for au,d in out.items():
        d['order']=try_order(q,ho,attempts[au])
        for group in d['locations'].values():
            group.sort()
    return out
