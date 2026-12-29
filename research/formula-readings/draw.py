"""All registered lot, cloth, hand and name locators. python3 -B draw.py RAW OUT PRIVATE"""
import csv,re,sys
from collections import Counter
from hashlib import sha256
from pathlib import Path
from unnamed import letters,documents,locate
from physician import save

FORMS="قرعه، قرعة، مندیل، منادیل، مناديل، دستمال، بیرون آور، بیرون بیاور، بیرون آر، بسر هر، برداشته بده، دست برده، دست برند، زیر پوش، روی آن را مستور، باسم هر".split('، ')
TESTS={letters(s):s for s in reversed(FORMS)}
def hits(forms):
    for key,r in forms.items():
        assert key and re.escape(key)==key
        yield r,re.compile('(?='+key+')')
def main(raw,out,private):
    counts=Counter();forms=list(hits(TESTS));rows=[];excerpts=[]
    private.mkdir(exist_ok=True)
    for pin,ps in documents(raw):
        text,pos=locate(ps)
        for original,pattern in forms:
            for m in pattern.finditer(text):
                a=m.start();b=a+len(letters(original))
                x=text[max(0,a-176):a];y=text[b:b+176]
                key=f'R{len(rows)+1:04}'
                flag=int(bool(re.search(r'الواح|لوح|كتاب|ورقه|صحيفه|مكاتيب|مكتوب|نامه|رقيم|توقيع|ارسال',x+y)))
                counts[pin[:2],original,flag]+=1
                rows.append(dict(id=key,work=pin,form=original,first=pos(a),last=pos(b-1),
                                 near=flag,sha256=sha256((x+text[a:b]+y).encode()).hexdigest()))
                excerpts.append(' '.join([key,pin,pos(a),x,'['+text[a:b]+']',y]))
    save(out/'draw-sites.csv',rows)
    (private/'draw.txt').write_text('\n'.join(excerpts)+'\n')
    print(len(rows),len(set(r['work'] for r in rows)),sum(r['near'] for r in rows))
    print(Counter(r['form'] for r in rows))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
