"""Test the fixed +1 displacement in VIII. Keep the two sets unordered in the reading deck.
python3 -B gate_shift.py RAW OUT PRIVATE deck
python3 -B gate_shift.py RAW OUT PRIVATE score
"""
from pathlib import Path
from collections import Counter
from math import fsum,log,sqrt
import sys

from gates import load
from gate_words import words, without
from unspaced import digest,write

ROWS=range(8,19)
COLS=range(1,20)
PANELS=('body','rubric','arabic')
INTRO="""Compare two sets of short passages from older religious writings. For each item marked X choose, by sense and any especially distinctive shared terms, the closest item marked Y, or '-' if none. Use a Y at most once. Keep the lists as given. Give a separate line per X in the format X01 Y12 H followed by a few words in English giving a specific reason. Use confidence H for strong, M for possible, L for weak. Distinguish a secure partial parallel from an exact match. Do not reconstruct a missing passage. Do not use outside sources, files or tools. Return only your answers, at most 400 words."""


def shuffle(label,ids):
    return sorted(ids,key=lambda i:digest('gate-27-'+label+'-'+str(i)))


def deck(text,out,private):
    keys,panels=[],[INTRO]
    for display,language,ids in [('X','arabic',ROWS),('Y','rubric',COLS)]:
        for j,i in enumerate(shuffle(language,ids),1):
            key=display+str(j).zfill(2)
            t=text[8,i,language].strip()
            panels.append(key+'  '+t)
            keys.append(dict(card=key,part=language,gate=i,sha256=digest(t)))
    write(out/'gate-cards.csv',keys)
    (private/'match.txt').write_text('\n\n'.join(panels)+'\n')


def measure(text,out,private):
    vocab={k:{w for w in without(words(t),set()) if w} for k,t in text.items()}
    assert len(vocab)==399
    df=Counter(w for v in vocab.values() for w in v)
    weights={w:log((len(vocab)+1)/(1+c))**2 for w,c in df.items()}

    def norm2(v):
        return fsum(weights[w] for w in v)

    pairs=[]
    shifts=[]
    def choose(i,s):
        return (i-1+s)%19+1
    for panel in ('rubric','body'):
        sim={}
        for i in COLS:
            for j in COLS:
                a,b=vocab[8,i,'arabic'],vocab[8,j,panel]
                den=sqrt(norm2(a)*norm2(b))
                common=a&b
                sim[i,j]=norm2(common)/den if den else 0.0
                terms=sorted(common,key=lambda w:(-weights[w],w))
                pairs.append(dict(target=panel,arabic=i,persian=j,score=round(sim[i,j],10),
                                  matches=len(common),top=' '.join(terms[:3])))
        for s in range(19):
            val=[sim[i,choose(i,s)] for i in ROWS]
            outrow=dict(target=panel,shift=s,total=round(fsum(val),10),
                        beats_same=sum(a>sim[i,i] for a,i in zip(val,ROWS)),
                        losses=sum(a<sim[i,i] for a,i in zip(val,ROWS)),
                        sole_best=sum(a>max(sim[i,k] for k in COLS if k!=choose(i,s)) for a,i in zip(val,ROWS)))
            shifts.append(outrow)
    write(out/'gate-similarities.csv',pairs)
    write(out/'gate-offsets.csv',shifts)
    with (private/'side.txt').open('w') as f:
        for i in COLS:
            print(i,text[8,i,'arabic'],'\n   ',text[8,choose(i,1),'rubric'],file=f)


if __name__=='__main__':
    raw,out,private=map(Path,sys.argv[1:4])
    text={(u,k,name):v for u,k,*values in load(raw) if u<9 for name,v in zip(PANELS,values)}
    {'deck':deck,'score':measure}[sys.argv[4]](text,out,private)
