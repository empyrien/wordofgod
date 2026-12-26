"""Implementation of Claude's frozen grammatical features. See grammar.md."""
from collections import Counter
from pathlib import Path
import re


def expressions():
    rules={'NOTICE':[],'DOCUMENT':[]}
    for line in (Path(__file__).parent/'rules.txt').read_text().splitlines():
        if line in rules:
            side=rules[line]
            continue
        code,pat=line.split(' ',1)
        pat=pat.replace(" B",r" (?:(?:بها|سلام|رحم|\d)\S*|من كل)")
        side.append((code[:-1],int(code[-1]),re.compile(r'(?<!\S)[وف]?(?:'+pat+r')(?!\S)')))
    return rules


RULES=expressions()


def features(words,side):
    intro=side=='NOTICE'
    if intro:
        last=max((i for i,t in enumerate(words) if re.fullmatch('[وف]?انته[يى]',t)),default=-1)
        words=words[last+1:]
    parts=[words] if intro or len(words)<=120 else [words[:80],words[-40:]]
    fields=[' '.join(ws) for ws in parts]
    counts=Counter()
    for code,weight,regex in RULES[side]:
        values=[]
        for s in fields:
            for hit in regex.finditer(s):
                values.append(weight*(2 if intro and s.count(' ',hit.start())<20 else 1))
        for axis in code:
            counts[axis]+=sum(values[-2:] if intro else values[:2])
    f,m,s,p=(counts[i] for i in 'FMSP')
    if not intro and s and not f+m:m=1
    return ((f-m)/(f+m+2),(p-s)/(p+s+2))


def notice(words):return features(words,'NOTICE')


def answer(words):return features(words,'DOCUMENT')


def score(q,r):return round(2*q[0]*r[0]+q[1]*r[1],6)


def check():
    assert [len(k) for k in RULES.values()]==[13,14]
    a=notice('ذكر ورقه عليها بهاء الله نمودند هذا ما نزل لها'.split())
    f=answer('يا امتي اشكري ربك بما ذكرناك و البهاء عليك'.split())
    pl=answer('يا احبائي اشكروا ربكم و البهاء عليكم'.split())
    assert a==(.875,-.875) and f==(7/9,-11/13) and pl==(0,.75)
    assert round(score(a,f),2)==2.10 and round(score(a,pl),2)==-.66
    assert notice('عليها بهاء الله انتهي'.split())==(0,0)
    assert answer(['س']*79+['يا']+['س']*70+['امتي']+['س']*39)==(0,0)
    assert notice(['لها']+['x']*20)==(.5,-.5)
    assert notice(['لها']+['x']*19)==(2/3,-2/3)
    assert notice(['لها']*4)==(.8,-.8)
