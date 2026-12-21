"""Report the held-author title screen, neighboring counts and visitation parallels."""
from pathlib import Path
from collections import Counter
from difflib import SequenceMatcher
import csv
import json
import re
import sys

sys.dont_write_bytecode = True
from check import HERE, HUNDRED, TEN, PRE, inv

NINETY = r"(?:تسع[يو]ن|نود)"
TWO = r"(?:ا?ثن(?:ان|ين|ي|ا|تا|تين|تان|تي)|دو)"
JOIN = r" *و? *"
DECIMAL = re.compile(r"(?<!\d)\d{2,3}(?!\d)")
TITLES = {"اسم":"علي", "وجه":"حسن", "ذكر":"جعفر"}
BOTH = re.compile(PRE + r"((اسم|وجه|ذكر) الل[هة] الاكبر)(?= |$)")
ALTERNATE = re.compile(PRE + r"((اسم|وجه|ذكر) الل[هة] اكبر)(?= |$)")
ENDING = re.compile(PRE + r"(هو المتكبر العلي العظيم)(?= |$)")


def either(x,y):
    return re.compile(PRE + '(' + x + JOIN + y + '|' + y + JOIN + x + r')(?= |$)')


NUMBERS = {110:either(HUNDRED,TEN),92:either(NINETY,TWO)}


def numbers(text, raw):
    for value, regex in NUMBERS.items():
        for m in regex.finditer(text):
            yield (value,m[1],1+text[:m.start(1)].count(' '))
    for m in DECIMAL.finditer(raw):
        if int(m[0]) in NUMBERS:
            yield (int(m[0]),m[0],1+len(inv.normalize(raw[:m.start()]).split()))


def run(collection, inspect=False):
    totals, counts, places, pairs, fives = Counter(), Counter(), [], [], {}
    for pin,row,b in sorted(inv.records(collection),key=lambda r:r[0]):
        paragraphs = inv.paragraphs(b)
        totals[pin[:2]] += 1
        found = {110:[],92:[]}
        for i,raw in enumerate(paragraphs,1):
            s=inv.normalize(raw)
            if (pin,i) in [('BB00207',7),('BB00670',1)]:
                fives[pin]=s.split()
            if DECIMAL.search(raw) or any(x in s for x in ('عشر','صد','تسعين','تسعون','نود')):
                for v,expr,start in numbers(s,raw):
                    found[v].append((i,start,expr))
            if 'اكبر' not in s and 'متكبر' not in s:
                continue
            for label,regex in [('title',BOTH),('variant',ALTERNATE),('ending',ENDING)]:
                for m in regex.finditer(s):
                    words=s[m.end():].split()
                    patronymic = len(words)>=3 and words[1] in ['بن','ابن']
                    if inspect and (pin.startswith('BH') or label=='ending'):
                        print(label,pin,i,s[max(0,m.start()-27):m.end()+55])
                    counts[(pin[:2],label)] += 1
                    places.append([pin,i,label,1+s[:m.start(1)].count(' '),m[1],
                                   TITLES[m[2]] if label=='title' else '',
                                   ' '.join(words[:3]) if patronymic else ''])
        for v in found:
            counts[(pin[:2],str(v))]+=len(found[v])
        for x in found[110]:
            for y in found[92]:
                if abs(x[0]-y[0])>1:
                    continue
                if inspect:
                    print('pair',pin,x,y,inv.normalize(paragraphs[x[0]-1])[:92])
                pairs.append([pin,*x,*y])
    a,b=fives['BB00207'],fives['BB00670']
    spans=[dict(BB00207=i+1,BB00670=j+1,words=n) for i,j,n in
           SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks() if n]
    detail=dict(works=totals,counts={' '.join(k):v for k,v in sorted(counts.items())},
                matching_blocks=spans)
    (HERE/'transfer.json').write_text(json.dumps(detail,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for name,fields,rows in [('titles','PIN paragraph screen word form proposed next_if_patronymic',places),
                             ('pairs','PIN paragraph110 word110 form110 paragraph92 word92 form92',pairs)]:
        with (HERE/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(fields.split())
            w.writerows(rows)
    print(detail['works'],detail['counts'],len(pairs))


if __name__=='__main__':
    assert {v for v,_,_ in numbers('بالليل ماة عشرة مرة وبالنهار اثني وتسعين مرة','')}=={110,92}
    assert {v for v,_,_ in numbers('صد و ده نود و دو','')}=={110,92}
    assert {v for v,_,_ in numbers('','٩٢ و ۱۱۰، ١١٠٠')}=={110,92}
    run(Path(sys.argv[1]), '--inspect' in sys.argv)
