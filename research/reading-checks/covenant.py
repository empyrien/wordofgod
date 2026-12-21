"""Index explicitly repeated dharr phrases and local context for covenant-plan.md."""
from collections import Counter
import csv
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
from turn import ASC, DESC, HERE, VOCAB, inv

NEAR = {'BB00008':207,'BB00023':66,'BB00026':3}


def run(folder):
    occurrences, nearby=[],[]
    for k,_,b in sorted(inv.records(folder),key=lambda r:r[0]):
        ps=[inv.normalize(p).split() for p in inv.paragraphs(b)]
        pos=[f'{p}.{j}' for p,words in enumerate(ps,1) for j in range(1,len(words)+1)]
        ws=[w for words in ps for w in words]
        for j in range(len(ws)-1):
            if 'ذر' not in ws[j]:
                continue
            m=re.fullmatch('[وفب]?(?:ال)?ذر(.*)',ws[j])
            if not m:
                continue
            n=j if m[1] else j+1
            word=m[1] or ws[n]
            if word in VOCAB:
                occurrences.append([k,pos[j],pos[n],VOCAB[word],ws[j],word,' '.join(ws[n+1:n+5])])
        if k in NEAR:
            p=NEAR[k]
            begin=sum(map(len,ps[:p-1]))
            end=begin+len(ps[p-1])
            for side,start,stop in [('before',max(0,begin-250),begin),('after',end,min(end+250,len(ws)))]:
                candidates=[]
                for i in range(start,stop):
                    if ASC.search(ws[i]) or DESC.search(ws[i]):
                        candidates.append(f'{pos[i]}={ws[i]}')
                        print(k,side,pos[i],' '.join(ws[max(0,i-4):i+5]))
                nearby.append([k,p,side,stop-start,' '.join(candidates)])
    expected={'BB00008':'1234','BB00026':'4321'}
    for pin,order in expected.items():
        found=[r for r in occurrences if r[0]==pin and r[1].split('.')[0]==str(NEAR[pin])]
        assert ''.join(str(r[3]) for r in found)==order
    for name,header,rows in [('dharr','PIN start head class phrase noun next_four',occurrences),
                             ('directions','PIN paragraph side available_tokens candidates',nearby)]:
        with (HERE/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(rows)
    print(Counter(x[0] for x in occurrences))


if __name__=='__main__':
    run(Path(sys.argv[1]))
