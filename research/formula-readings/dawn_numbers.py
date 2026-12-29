"""Four candidate senses of the Friday sentence. Retain the losing comparisons.
python3 -B research/formula-readings/dawn_numbers.py QURAN_JSON SIMPLE_CLEAN OUT
"""
import re
import sys
import json
from pathlib import Path
from collections import Counter
from moon import LET, value
from moon_limits import source
from numeral_advice import write

CLOCK = "ليل نهار يوم فجر صبح ضحي عصر عشاء سحر شمس قمر نجم".split()
DAY = CLOCK + ['جمعة']
RANK = {c:i+1 for i,c in enumerate(LET)}
RANK.update({'ء':1,'ة':5})
RECKON = re.compile('حساب')
NARROW = re.compile('اياب|ماب')
BROAD = re.compile('اياب|ماب|رجع|راجع|مرجع|عود|يعيد|معاد|مرد|مصير|انقلب|ينقلب|منقلب|ردوا|يرد')

def text(word):
    return word.translate(str.maketrans('ىأإٱآ','ياااا'))

def chapter(name):
    t = text(name)
    return t[2:] if t.startswith('ال') else t

def rank(word):
    return sum(RANK[c] for c in word)

def counts(out, suras):
    titles={s['id']:chapter(s['name']) for s in suras}
    assert len(titles)==114 and titles[89]=='فجر'
    rows=[]
    for i,t in titles.items():
        for term in DAY:
            for article in (1,0):
                name='ال'*article + term
                rows.append((i,int(t in CLOCK),term,article,value(name),i-1-value(name)))
    write(out,'dawn-orders','sura clock_title word article abjad preceding_minus_abjad',rows)
    for a in (1,0):
        print('article',a,'clock titles and any word leaving one',
              [(s,t)for s,c,t,b,v,d in rows if c and t in CLOCK and b==a and d==1])
        print('day at any title',[(s,t)for s,c,t,b,v,d in rows if b==a and t in ('يوم','نهار','جمعة')and d==1])
    rows=[]
    for t in DAY:
        for a in (1,0):
            name='ال'*a + t
            f='ال'*a + 'فجر'
            rows.append((t,a,len(name),value(name),value(f)-value(name),rank(name),rank(f)-rank(name)))
    assert (value('اليوم'),value('الفجر'),rank('يوم'),rank('فجر'))==(87,314,29,40)
    write(out,'dawn-ranks','word article length abjad dawn_less_word ordinal dawn_less_ordinal',rows)
    # Named options recorded before the calculation. Not a fitted model.
    rows=[('prayers',u,'weekday',d,u-d)for u in (11,13)for d in (6,7)]
    rows.extend(('year',1260,'day',d,1260-d) for d in (1000,50000))
    rows.extend(('written',value('سر'),'double_r',r, value('سر'+'ر'*r)) for r in (0,1))
    assert rows[-2][-1]==260 and rows[-1][-1]==460
    write(out,'dawn-rivals','input quantity option argument result',rows)

def ends(out, data):
    rows=[]
    for edition,verses in data.items():
        length=Counter(s for s,v in verses)
        for (s,v),words in verses.items():
            here=' '.join(map(text, words))
            prev=' '.join(map(text,verses.get((s,v-1),())))
            pair=prev+' '+here
            flags=[int(bool(pat.search(pair)))for pat in (RECKON,NARROW,BROAD)]
            if v==length[s] or (all(flags[::2]) and v>1):
                rows.append((edition,s,v-1,v,int(v==length[s]),*flags,
                             int('ايابهم' in prev and 'حسابهم' in here)))
    write(out,'dawn-endings','edition sura from_verse through_verse end hisab iyyab_maab broad both_exact',rows)
    for k in data:
        ends=[r for r in rows if r[0]==k and r[4]]
        assert len(ends)==114
        print(k,'reckoning in final two',[r[1]for r in ends if r[5]])
        print('and return', [r[1]for r in ends if r[5] and r[7]])
        print('whole book both', [(r[1],r[2])for r in rows if r[0]==k and r[6] and r[5]])
        print('final or adjacent broad',[(r[1],r[2])for r in rows if r[0]==k and r[7]and r[5]])

def run(j,s,out):
    data=source(j,s)
    out.mkdir(exist_ok=True,parents=True)
    counts(out,json.loads(j.read_text()))
    ends(out,data)

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
