"""Locate claimed pairings of Letters, first unit or formula with individual signs."""
from collections import Counter
import csv
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from mirrors import HERE, inv

ANCHORS = {
    'living':r'حروف\s*(?:ال)?حي(?:ين|ه|ا|ي)?\b|هياكل\s*(?:ال)?حي\b',
    'first':r'واحد\s*(?:ال)?اول(?:ي|يه)?\b',
    'formula':r'بسمل[ةه]|بسم\s*الله\s*(?:(?:ال)?امنع\s*(?:ال)?اقدس|الرحمن\s*الرحيم)',
    'first_verse':r'(?:ايت|اي[ةه]|بسمل[ةه])\s*(?:ال)?اول(?:ي)?\b',
}
LETTERS = (r'(?:ا?لف|با|سين|ميم|لام|هاء|ها|راء|حا|نون|عين|يا|قاف|دال|را|ب|س|م|ا|ل|ه|ر|ح|ن|ع|ي|ق|د)ء?')
# Includes forms ambiguous in Persian. Report the locations, not raw counts as evidence.
SIGNS = {
    'explicit':r'(?:حرف|اسم|حروف|كلمه|رتبه|نقطه|خاتم|ختم)\s*(?:ال)?'+LETTERS+r'\b',
    'last_two': r'(?<!\S)[وفب]?(?:ال)?(?:سين|ميم|دال|ياء)(?!\S)',
    'edges':r'(?<!\S)[وفب]?(?:ال)?(?:اخير|اخر|اخري|اخيره|تاسع عشر|نوزدهم|هيجدهم)(?!\S)',
    'count':r'ثماني\S*\s*عشر|هجده|هيجده|هژده|ثمان\s*و\s*عشر|تسع\S?\s*عشر|نوزده',
    'person':r'محمد ابن|محمد بن|حسن ابن|حسين ابن|علي (?:ابن|بن)|موسي ابن|جعفر ابن|فاطم|ابواب الاربعه|ابواب اربع',
}


def run(folder, inspect=()):
    pats = {k:re.compile(s) for k,s in (ANCHORS|SIGNS).items()}
    rows, counts = [], Counter()
    for pin,_,raw in sorted(inv.records(folder),key=lambda x:x[0]):
        family=pin[:2]
        counts[family,'works']+=1
        for i,p in enumerate(inv.paragraphs(raw),1):
            s=inv.normalize(p).replace('ة','ه')
            anchors=[k for k in ANCHORS if pats[k].search(s)]
            if not anchors:
                continue
            counts[family,'anchor']+=1
            kinds=[k for k in SIGNS if pats[k].search(s)]
            if not kinds:
                continue
            counts[family,'retained']+=1
            rows.append([pin,i,' '.join(anchors),' '.join(kinds)])
            for k in kinds:
                counts[family,k]+=1
            if inspect and any(k in inspect for k in kinds):
                print(pin,i,' '.join(anchors),'/',' '.join(kinds))
                selected=[m for k in kinds if k in inspect for m in pats[k].finditer(s)]
                starts=[]
                for m in sorted(selected,key=lambda m:m.start()):
                    if not starts or m.start()-starts[-1]>66:
                        starts.append(m.start())
                print(' … '.join(s[max(0,j-52):j+75] for j in starts))
    with (HERE/'letter-places.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['PIN','paragraph','anchor','cue'])
        w.writerows(rows)
    print(counts)


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2:])
