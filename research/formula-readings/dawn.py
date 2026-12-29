"""Proximity searches for the Berlin closing lines. Coordinates only.
python3 -B research/formula-readings/dawn.py RAW OUT PRIVATE
"""
from collections import Counter,defaultdict
from bisect import bisect_right
import re
import sys
from pathlib import Path
from itertools import groupby
from numeral_advice import GROUP,alphabet,records,write

# Match substrings. A grammatical reading must be established by inspection.
QUERIES = {
    'day':r'(?:عدد|عد[ةه])(?:ال)?يوم|(?:ال)?يوم(?:ب)?(?:عدد|عد[ةه])',
    'ranks_before':r'مراتب(?:ال)?قبل|قبلمراتب',
    'number_of':r'(?:عد[ةه])(?:ال)?(?:يوم|ايام|سن[ةه]|سنين|عام|اعوام|اسم|سور[ةه]?|ليل[ةه]?|حرف|حروف|ساعة|ساع[ةه]|الجمع[ةه]|فجر|صلا[ةه]|ركع[ةه]|شهر|الشهور|ابجد|ارقام|مرتبة|مراتب)',
    'return_reckoning':r'ايابهم.{0,18}حسابهم|حسابهم.{0,18}ايابهم',
    'rising_need':r'طلوع(?:ال)?(?:عجز|فجر)',
    'before_dawn':r'قبل(?:طلوع|مطلع|ظهور)?(?:ال)?فجر',
    'dawn':r'الفجر(?![ةه])',
    'daybreak':r'مراتبقبل|قبلمراتب|مطلعالفجر',
    'conditional':r'(?:فان[ه]|اذ[ا])نقصمن',
    'beginning':r'(?:مبد[ءأاإئ]|بد[ءاو]|بدئ)(?:و|الي)(?:ال)?(?:ماب|معاد|عود|رجوع|اياب)',
    'secret':r'سر(?:ال)?(?:مبد[اءئ]|ماب|معاد)',
    'year':r'(?:سن[ةه]|عام)(?:ال)?(?:مشهور|مستور)',
    'dual':r'(?:ال)?(?:غيبتين|غربتين|هجرتين|جفرتين|جز[ءئي]ين|جهتين|حجتين|قبلتين|نفختين|جنتين)',
}
FIXED={k:re.compile(v)for k,v in QUERIES.items()}
CONTEXT = {
    'subtract':(r'مراتب', r'نقص|ينقص|منقوص|تنقص|ناقص|اطرح|متناقص|طرح|حطمن|اسقط|انقص|كمنما|كمنمود',10),
    'chapter':(r'مراتب',r'^(?:[وبفكل]{0,2})?(?:ال)?سور(?:[ةه]|ات)?$',10),
    'rank_day':(r'مراتب',r'يوم|ايام|نهار',10),
    'rank_value':(r'مراتب',r'ابجد|حساب|عدد|ارقام|رقوم|حروف|احرف|الحرف|جامع[ةه]',10),
    'rank_dawn':(r'مراتب',r'فجر|سحر|صباح|الفلق|مطلع|المطالع|صبح',19),
    'dawn_number':(r'الفجر(?![ةه])',r'عدد|حساب|رقوم|حروف|نقص|مراتب|الارقام|ابجد|تسع[ةه]?وثمانين',25),
    'friday_number':(r'الجمع[ةه]',r'عدد|حساب|نقص|مراتب|ابجد|ارقام',19),
    'day_number':(r'^(?:[وفب])?(?:ال)?يوم$',r'عدد|^[وفبل]?عد[ةه]$|ارقام|ابجد',5),
    'rank_before':(r'مراتب',r'^[وفب]?قبل$',4),
    'opposites':(r'المشهور',r'مستور',25),
}
PAIRS={k:(re.compile(a),re.compile(b),n)for k,(a,b,n)in CONTEXT.items()}


def run(raw,out,private):
    out.mkdir(parents=True,exist_ok=True)
    private.mkdir(parents=True,exist_ok=True)
    _,t=alphabet(raw)
    results=[]
    pairindex=defaultdict(list)
    wanted={}
    for k,(a,b,d)in PAIRS.items():
        for tid,w in enumerate(t):
            if a.search(w):pairindex[tid].append(k)
        wanted[k]={tid for tid,w in enumerate(t)if b.search(w)}
    for pin,f,lang,stops,w in records(raw,GROUP):
        words=[t[x]for x in w]
        starts=[0]
        for word in words:starts.append(starts[-1]+len(word))
        z=''.join(words)
        def mark(k,i,j):
            results.append((pin,f,k,bisect_right(stops,i)+1,bisect_right(stops,j)+1,i+1,j+1))
        for k,pat in FIXED.items():
            for match in pat.finditer(z):
                i=bisect_right(starts,match.start())-1
                j=bisect_right(starts,match.end()-1)-1
                mark(k,i,j)
        for i,x in enumerate(w):
            for k in pairindex.get(x,()):
                d=PAIRS[k][-1]
                for j in range(max(0,i-d),min(i+d+1,len(w))):
                    if w[j]in wanted[k] and j!=i:
                        mark(k,min(i,j),max(i,j))
    hits=sorted(set(results))
    write(out,'dawn-places','work family query paragraph last_paragraph first last',hits)
    stats=[]
    for k in list(QUERIES)+list(CONTEXT):
        for panel in GROUP:
            a=[r for r in hits if r[0][:2]==panel and r[2]==k]
            stats.append((k,panel,len(a),len({(r[0],r[3])for r in a}),len({r[0]for r in a}),len({r[1]for r in a})))
    write(out,'dawn-counts','query panel spans paragraphs works families',stats)
    # Private concordance. Never copy complete source files into results.
    select=defaultdict(list)
    for p,f,k,n,m,i,j in hits:select[p].append((k,n,i-1,j))
    forms=(s.rstrip('\n').split('\t')for s in (raw/'forms.tsv').open()if s[:2]in GROUP)
    with (private/'dawn.tsv').open('w',encoding='utf8')as o:
        for pin,group in groupby(forms,key=lambda r:r[0]):
            if pin not in select:continue
            words=[u for _,n,*a in group for u in a]
            for k,n,i,j in select[pin]:
                print(k,pin,n,i+1,j,' '.join(words[max(i-13,0):i]),' '.join(words[i:j]),' '.join(words[j:j+13]),sep='\t',file=o)
    print(len(hits),'spans',len(select),'records')
    for k in list(QUERIES)+list(CONTEXT):print(k,*(a[2]for a in stats if a[0]==k))


if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
