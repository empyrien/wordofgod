"""Gather contexts for the command in IX.16 across the inventory and typed copies.
python3 -B derive.py RAW PREP OUTPUT [PRIVATE_NOTES]
Signals over-retrieve by design. They are filters for reading, not classifiers.
"""
from collections import Counter
from pathlib import Path
from functools import lru_cache
import sys,re
from springs import fold,write,corpora

R=28
KEYS={
    'extract':r'ستخر[اج]|ستخريج|استخراج|برگرفت|بيرون[اآ]?ور|استنباط|ستنبط',
    'derived':r'شتق|اشتقاق|انشقاق|تصريف|صرفتم|صيغه|صيغ[ةا]|صيغا|تصاريف|اشتق',
    'begin':r'مبادي|مبدا|مبدء|مباديء|مبادئ|مباديي',
    'attributed':r'نسب|اضاف',
    'name':r'(?:^|^[وف]?[بلك]?)(?:ال|لل)?اسم(?!ا[علو])|اسماء|اسماي|اسماو|نام(?:ها)?$',
    'letter':r'حرف|حروف|احرف|كلم[ااته]|لفظ|الفاظ|كلمات',
    'number':r'عدد|عداد|حسب|حساب|ابجد|نقط|هندس|ارقام|رقم|مساو|يعادل|عادل|يعدل|تعديل|شمار|ضرب|جمل$',
    'matter':r'كيميا|الزيبق|زنبق|زئبق|زرنيخ|جي[وو]ه|معدن|فضه|ذهب|فضة|اكسير|صنع[هة]|الذهب|الفض|نحاس|الحديد|الرصاص|حجر|فرار|موازين|ميزان',
    'forms':r'كثير|اكثر|كثر|تضاعف|ضعف|تصريف|صيغه|صيغ|افعال|اوزان|اشتق|فاعل|مفعول|نحو|فعل|رسم|توليد|ضرب|ميزان|قواعد|لسان|لغ[هة]|اشتقاق',
    'god':r'الله|خدا|باري|حق',
}
RX={k:re.compile(s) for k,s in KEYS.items()}
ALL=re.compile(r'(?:من|عن|از)(?:كل|هر)(?:واحد|يك)?(?:ال)?(?:اسم|نام)')
ROOTS=re.compile('(?:مبادي|مباديء|مبدا|مبدء|مباديي)(?:ال)?اسما')
ATTR=re.compile('نسب.{0,5}(?:الي|به)(?:الله|خدا|الحق)')
STEMS=re.compile('|'.join(KEYS[k] for k in ('extract','derived','begin','attributed')))
# Allow the 1-4 words around the cue to have been joined or divided.


@lru_cache(220000)
def language(t):
    return tuple(k for k,v in RX.items() if v.search(t))


def collect(w):
    for i,t in enumerate(w):
        if not STEMS.search(t) and not (('من' in t or 'از' in t or 'عن' in t) and
                                   ALL.search(''.join(w[i:i+5]))):continue
        near=''.join(w[i:i+6])
        tags=set(language(t))
        whole=ALL.search(near)
        labels=sorted(tags & {'extract','derived'})
        if 'begin' in tags and ROOTS.search(near):labels.append('principles')
        if 'attributed' in tags and ATTR.search(near):labels.append('ascribe')
        if whole and whole.start()<len(t):labels.append('each')
        if not labels:continue
        l=max(i-R,0)
        r=min(i+R+1,len(w))
        words=w[l:r]
        flags={k for word in words for k in language(word)}
        if not flags & {'letter','name'} and not {'principles','each'}.intersection(labels):continue
        yield i,labels,flags,words,l


def main(raw,prep,out,private=None):
    examples=['امرناك من قبل ان تستخرجن من كل اسم ما يمكن ان تستخرج منه ثم تنسب الى الله',
              'از هر نام اشتقاق', 'ان يكثرن مبادى الا سماء كلها', 'تستخرجون من الحروف بالعدد']
    for s,label in zip(examples,('each','derived','principles','extract')):
        assert any(label in t[1] for t in collect(list(map(fold,s.split()))))
    tags=list(KEYS)+['each','principles','ascribe']
    rows=[]
    f=private.open('w') if private else None
    counts=Counter()
    for src,h,w,pos in corpora(raw,prep):
        counts[src]+=1
        for i,labels,flags,words,left in collect(w):
            p,k=pos[i] if pos else ('','')
            near=''.join(words)
            row=dict(site=len(rows)+1,source=src,id=h,paragraph=p,word=k,
                     offset=i+1,match='+'.join(labels))
            for tag in tags:
                row[tag]=int(tag in flags) if tag in KEYS else int(bool(
                    {'each':ALL,'principles':ROOTS,'ascribe':ATTR}[tag].search(near)))
            rows.append(row)
            if f:
                phrase=' '.join(words[:i-left]+['['+words[i-left]+']']+words[i-left+1:])
                print(row['site'],h,p or 0,i+1,row['match'],phrase,file=f)
    if f:f.close()
    out.mkdir(exist_ok=True,parents=True)
    write(out/'derive.csv',' '.join(rows[0]),rows)
    print(counts,len(rows),Counter(r['match'] for r in rows))
    print('each with extract or derive',[(r['id'],r['paragraph'],r['match']) for r in rows
                  if r['each'] and (r['extract'] or r['derived'])])


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
