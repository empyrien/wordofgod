"""Locate forms of 'fourteen letters', with wider matches to audit false positives."""
import csv
from collections import Counter
from pathlib import Path
import re
import sys
sys.dont_write_bytecode=True
from check import HERE,inv

N=re.compile(r'(?<!\S)(?:[وف]?[بلك]?(?:ال)?(?:اربع[هة]? *عشر[ةها]?|چهار *ده|ذكرتالرقم))(?!\S)')
LETTER=re.compile(r'[وف]?[بلك]?(?:ال)?(?:حرف|حروف|احرف)(?:ا|ي|ها|هم|هما|كم|ه|اته|ات)?$')


def find(p):
    normalized=inv.normalize(re.sub(r'(?<!\d)\d+(?!\d)',lambda m:
        ' ذكرتالرقم ' if int(m[0])==14 else ' ',p))
    for m in N.finditer(normalized):
        prior=normalized[:m.start()].split()
        after=normalized[m.end():].split()
        near=[]
        for step,words in [(-1,prior[-6:][::-1]),(1,after[:6])]:
            for i,w in enumerate(words,1):
                if LETTER.fullmatch(w):
                    near.append((step*i,w))
        if near:
            dist,word=min(near,key=lambda v:abs(v[0]))
            label=m.group().replace('ذكرتالرقم','14')
            yield len(prior)+1,label,dist,word,' '.join(prior[-22:]+['['+label+']']+after[:22])


def main(folder,inspect=False):
    rows=[]
    for pin,_,raw in sorted(inv.records(folder),key=lambda r:r[0]):
        for num,p in enumerate(inv.paragraphs(raw),1):
            if not any(s in p for s in ['ح','حـ']):
                continue
            for pos,label,distance,word,clip in find(p):
                rows.append([pin,num,pos,label,distance,word])
                if inspect:
                    print(pin,num,pos,clip)
    with (HERE/'fourteen.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['pin','paragraph','word_with_14_retained','form','offset','letters_form'])
        w.writerows(rows)
    assert any(r[:2]==['BB00014',93] for r in rows)
    print(Counter((r[0][:2],abs(r[4])==1) for r in rows))


if __name__=='__main__':
    main(Path(sys.argv[1]),'--inspect' in sys.argv)
