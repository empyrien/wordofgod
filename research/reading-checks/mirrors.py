"""A deliberately inclusive index for mirrors-plan.md. Read every hit in context."""
import csv
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'partial-inventory'))
import inventory as inv

# A word like مرات can instead mean 'times'. False positives are kept.
M = re.compile(r'م(?:ر[ءئؤ]?ا[ءئ]?ت|را[يئ]ا|ر[ءئ]ات|رايه|رائيا|رائات)')
S = re.compile(r'شمس|افتاب|خورشيد')
L = re.compile(r'(?:لا|لن|لم|غير|نا|بي|بلا|دون|وراء|فوق|خارج|باين)\s{0,1}'
               r'(?:ال)?(?:تناهي|متناه|نهاي|نها|منتهي|قدر|تعداد|عد|شمار|احص|حص|حد|محدود|يحص|تحص|يعد|تعد|ينته|تنته|انتها|انحصار)'
               r'|(?:حد|عدد|انتها|نهاي|احصا|حصر)\S* (?:ندار|نيست|ناپذير|لا |لن )'
               r'|ما لا (?:ي|ت)(?:حص|عد)|غير (?:ال)?(?:محصور|معدود)')
N = re.compile(r'عدد|الحي\b|حروف حي\b|ثماني\S* عشر|هجد\S*|تسع\S* عشر|نوزده|الواحد\b')
KNOWN = {('BB00003',1733), ('BB00003',3756), ('BB00005',630), ('BB00035',51)}


def run(folder, mode=None):
    rows, counts = [], Counter()
    for pin, _, b in sorted(inv.records(folder, 'BB'), key=lambda x:x[0]):
        counts['works'] += 1
        ps = [inv.normalize(x).replace('ة', 'ه') for x in inv.paragraphs(b)]
        counts['paragraphs'] += len(ps)
        for i, p in enumerate(ps):
            if not M.search(p):
                continue
            masks = []
            for j in range(max(0, i - 1), min(len(ps),i + 2)):
                part = ps[j]
                masks.append((j-i, S.search(part), L.search(part), N.search(part)))
            same = bool(S.search(p) and L.search(p))
            pair = [k for k,s,l,_ in masks if k and (s or S.search(p)) and (l or L.search(p))]
            flags = dict(known=(pin,i+1) in KNOWN, sun=bool(S.search(p)), bound=bool(L.search(p)),
                         names_or_number=bool(N.search(p)), both=same,
                         adjacent_only=bool(pair and not same))
            counts['candidate'] += 1
            counts.update([k for k,v in flags.items() if v])
            rows.append([pin,i+1,*map(int,flags.values()),','.join(map(str,pair)) if not same else ''])
            if mode and (mode=='all' or flags[mode]):
                print(pin,i+1,','.join(k for k,v in flags.items() if v))
                if mode=='adjacent_only':
                    print(' | '.join(ps[i+k] for k in sorted([0,*pair])))
                elif mode in ('both','bound'):
                    print(p)
                else:
                    print(' … '.join(p[max(0,m.start()-38):m.end()+54] for m in M.finditer(p)))
    with (HERE/'mirrors.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['PIN','paragraph',*flags,'adjacent_offset'])
        w.writerows(rows)
    print(counts)


if __name__=='__main__':
    run(Path(sys.argv[1]),sys.argv[2] if len(sys.argv)>2 else None)
