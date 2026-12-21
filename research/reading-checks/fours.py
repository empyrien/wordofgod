"""Concordance for fours-plan.md. The ordered digit strings name candidates only."""
from collections import Counter, defaultdict
import csv
from itertools import combinations
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from positions import HERE, inv, EXPECTED

AR_PREFIXES = ('','و','ف','ب','ك','ل','وب','فب','وك','فك','ول','فل')
GROUPS = {
    'river':('ماء ما مياه اب','لبن شير','خمر خمرة خمره شراب باده مي','عسل انگبين'),
    'color':('ابيض بيضا بيضاء بياض سفيد سپيد','اصفر صفرا صفراء اصفرار صفره صفرة زرد',
             'اخضر خضرا خضراء خضرة خضره سبز','احمر حمرا حمراء حمره حمرة محمر سرخ'),
    'act':('تسبيح تسبيحا سبحت','تحميد تحميدا حمدت','تهليل تهليلا هللت وحدت','تكبير تكبيرا كبرت')
}
# In Persian and Arabic "وحدت" can also be a noun. Never count hits without reading.
EXTRAS = {'توحيد','توحيدا'}
AMBIG = set('ما اب شير مي شراب وحدت زرد سرخ'.split())


def forms(broad=False):
    out = defaultdict(set)
    for group,items in GROUPS.items():
        for no,variants in enumerate(items,1):
            expanded = variants.split()
            if broad:
                expanded += {('river',1):['ماءا','ماا'], ('river',2):['لبنا'],
                             ('river',3):['خمرا','شرابا'], ('river',4):['عسلا'],
                             ('act',2):['تمجيد','تمجيدا'], ('color',1):['تبييض'],
                             ('color',2):['تصفير'], ('color',3):['تخضير'],
                             ('color',4):['تحمير']}.get((group,no),[])
            for base in expanded + (sorted(EXTRAS) if group=='act' and no==3 else []):
                for prefix in AR_PREFIXES:
                    for art in ('','ال'):
                        pad = 'ل' if art and prefix.endswith('ل') else art
                        out[prefix+pad+base].add((group,str(no),base))
    return out


LEX = forms()
BROAD = forms(True)
FORMULAS = {
    ('سبحان','الله'):'1',('الحمد','لله'):'2',('لا','اله','الا','الله'):'3',
    ('الله','اكبر'):'4'
}
FORMHEAD = {x+k[0]:(k[1:],v) for x in ('','و','ف') for k,v in FORMULAS.items()}


def markers(ps, broad=False):
    lookup = BROAD if broad else LEX
    for p,words in enumerate(ps,1):
        for n,w in enumerate(words):
            for g,d,b in sorted(lookup.get(w,())):
                yield p,n+1,g,d,w,b
            if broad and w in {'سبحانك','وسبحانك','فسبحانك'} and words[n+1:n+2]==['اللهم']:
                yield p,n+1,'act','1',w+' اللهم','fixed'
            if w in FORMHEAD:
                tail,d = FORMHEAD[w]
                if tuple(words[n+1:n+1+len(tail)])==tail:
                    yield p,n+1,'act',d,' '.join([w,*tail]),'fixed'


def windows(marks, which, extra):
    # Every minimal paragraph range of length one through five covering
    # the four members of each specified vocabulary.
    byp=defaultdict(list)
    for mark in marks:
        if mark[2] in which and (extra or mark[-1] not in EXTRAS):
            byp[mark[0]].append(mark)
    last = 0
    for p in sorted(byp):
        seen=set()
        for start in range(p,max(0,p-5),-1):
            if start<=last:
                break
            for row in byp.get(start,()):
                seen.add(row[2:4])
            if len(seen)==4*len(which):
                yield start,p,[row for k in range(start,p+1) for row in byp.get(k,())]
                last=start
                break


def names(person,i):
    # Optional attached prefixed waw between each person. The letter is
    # required, but the white space following it varies in this inventory.
    given,*patronymic=person.split()
    assert not patronymic or patronymic[0]=='ابن'
    word = {'فاطمة':'فاطم[ةه]','حسن':'(?:ال)?حسن','حسين':'(?:ال)?حسين'}.get(given,given)
    if i in (0,1):
        word+='ا?'
    if i==0:
        word='[وف]?[ب]?'+word
    if patronymic:
        word+=' (?:ابن|بن) '+('(?:ال)?' if patronymic[1] in ('حسن','حسين') else '')+patronymic[1]
    return word


PATTERNS = {t:re.compile(r'(?<!\S)'+' و ?'.join(names(x,i) for i,x in enumerate(order))+r'(?!\S)')
            for t,order in [('full',EXPECTED),('given',[x.split()[0] for x in EXPECTED])]}


def rosters(ps):
    text=' '.join(' '.join(p) for p in ps)
    if 'فاطم' not in text or 'جعفر' not in text:
        return
    for kind,pat in PATTERNS.items():
        for m in pat.finditer(text):
            first=len(text[:m.start()].split())
            last=first+len(m[0].split())-1
            idx=0
            found=[]
            for i,p in enumerate(ps,1):
                for b in (first,last):
                    if idx<=b<idx+len(p):
                        found.append(f'{i}.{b-idx+1}')
                idx+=len(p)
            assert len(found)==2
            yield [kind,*found,' '.join(text[m.end():].split()[:6])]


def check():
    toy = list(markers(['الماء اللبن العسل'.split(),['الخمر'],['الماء'],['العسل','اللبن','الخمر']]))
    assert [(a,b) for a,b,_ in windows(toy,['river'],False)] == [(1,2),(3,4)]
    assert not list(windows(toy,['river','act'],False))
    assert not list(rosters([(' و '.join(EXPECTED)).replace('موسي','جعفر').split()]))


def main(folder,broad=False):
    check()
    rows,names_found=[],[]
    groups = [(g,) for g in GROUPS]+list(combinations(GROUPS,2))+[tuple(GROUPS)]
    for pin,_,raw in sorted(inv.records(folder),key=lambda x:x[0]):
        ps=[inv.normalize(p).split() for p in inv.paragraphs(raw)]
        names_found.extend([pin,*x] for x in rosters(ps))
        marks=list(markers(ps,broad))
        possible={g for g in GROUPS if len({m[3] for m in marks if m[2]==g})==4}
        for tup in groups:
            if not possible.issuperset(tup):
                continue
            for extra in ([False,True] if 'act' in tup else [False]):
                for a,b,used in windows(marks,tup,extra):
                    detail = ' '.join(f'{p}.{n}={k[0]}{v}:{w}' for p,n,k,v,w,_ in used)
                    rows.append([pin,a,b,'+'.join(tup),int(extra),
                                 *(''.join(m[3] for m in used if m[2]==g) for g in GROUPS),
                                 int(any(m[-1] in AMBIG for m in used)),detail])
    for name,header,data in [
        ('fours-expanded' if broad else 'fours','PIN first last group allow_tawhid river color act ambiguous keys',rows),
        ('name-lists','PIN list start end next_six_words',names_found)]:
        with (HERE/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(data)
    for maxwidth in (2,5):
        print('Paragraphs <=',maxwidth)
        print(Counter((r[0][:2],r[3],r[4]) for r in rows if r[2]-r[1]<maxwidth))
    print('Name sequences',len(names_found))


if __name__=='__main__':
    main(Path(sys.argv[1]),"--expand" in sys.argv)
