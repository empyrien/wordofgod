"""Check transmission of the five exceptional attributes in opposite-plan.md.
python3 -B research/opus-third/opposite.py COLLECTION OUT
"""
import csv
import json
from pathlib import Path
import sys
from collections import Counter
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'order'))
from lists import LETTERS,normalize,records,paragraphs
from counts import ABC

OTHER={127,142,144,162,177,192,141,143,148,161,178,180,189}
FRIDAY={230,236,168,251}
FORECAST={9:'بظاهريتك',12:'بسلطانيتك',16:'بقدميتك',18:'بعبدانيتك',26:'بعنانيتك'}
GROUP=OTHER|FRIDAY|{664,681}


def run(raw):
    rows=[]
    tokens=[]
    for p,line in enumerate(paragraphs(raw),1):
        tokens.extend((w,p,j) for j,w in enumerate(normalize(line).split(),1))
    prev=0
    for i,(w,p,j) in enumerate(tokens[:-1]):
        if w!='ذات' or tokens[i+1][0] not in LETTERS:
            continue
        word=tokens[i+1][0]
        # Limit the search to this petition. The previous name and next complete
        # basmala or invocation, whichever is later, are barriers.
        start=next((k for k in range(i-1,prev-1,-1)
                    if tokens[k][0] in ('سبحانك','وسبحانك','بسم','بسمه')),prev)
        stop=next((k for k in range(i+2,len(tokens)) if
                    tokens[k][0] in ('سبحانك','وسبحانك','بسم','بسمه')
                    or (tokens[k][0]=='ذات' and k+1<len(tokens) and tokens[k+1][0] in LETTERS)),len(tokens))
        def attr(u,v):
            k=next((m for m in range(u,v) if tokens[m][0] in ('التي','الذي')),u)
            return tokens[k-1] if k>u else ('',None,None)
        pre,post=attr(start,i),attr(i+2,stop)
        rows.append(dict(order=len(rows)+1,para=p,word=j,name=word,letter=LETTERS[word],
                         prior=pre[0],prior_p=pre[1],prior_w=pre[2],
                         after=post[0],after_p=post[1],after_w=post[2]))
        prev=i+2
    return rows


def read(folder):
    texts={}
    for pin,_,raw in records(folder,'BB'):
        n=int(pin[2:])
        if n in GROUP:
            texts[n]=run(raw)
    assert set(texts)==GROUP
    for i in (664,681):
        assert ''.join(r['letter'] for r in texts[i][:28])==ABC
    prior=json.loads((HERE.parent/'nineteen/affirmation.json').read_text())['BB00681']
    src=[t['prior'] for t in texts[681][:28]]
    assert src==prior['attributes']
    assert {i:w for i,w in enumerate(src,1) if w[1:2]!=ABC[i-1]}==FORECAST
    return texts


def entries(n,items):
    field='after' if n in (168,251) else 'prior'
    return [(t['letter'],t[field]) for t in items]


def indexed(n,items):
    # The first occurrence of each named letter is used. No rescuing a miss
    # with a later occurrence. Record all rows for checking missing or repeated names.
    d={}
    for x,y in entries(n,items):
        d.setdefault(x,y)
    return [(c,d[c]) if c in d else ('','') for c in ABC]


def scores(source,target):
    def stats(pick):
        pairs=[(source[i-1],target[i-1]) for i in pick]
        return [sum(1 for (a,x),(b,y) in pairs if expr(a,x,b,y))
                for expr in (lambda a,x,b,y:a==b,lambda a,x,b,y:a==b and bool(y),
                             lambda a,x,b,y:a==b and x[1:2]==y[1:2] and len(y)>1,
                             lambda a,x,b,y:a==b and x==y and bool(y),
                             lambda a,x,b,y:x==y and bool(y))]
    return stats(FORECAST)+stats([j for j in range(1,29) if j not in FORECAST])+stats(range(1,29))


def write(out,name,head,data):
    with (out/name).open('x') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head)
        w.writerows(data)


def pid(n):
    return f'BB{n:05}'


def main(folder,out):
    texts=read(folder)
    ref=entries(681,texts[681])[:28]
    dest=entries(664,texts[664])[:28]
    observed=scores(ref,dest)
    assert scores(ref,ref)[-2:]==[28,28]
    lines=[]
    for n,rows in sorted(texts.items()):
        ordered=entries(n,rows[:28])
        ordered += [("","")]*(28-len(ordered))
        lines.append([pid(n),'by letter',0,*scores(ref,indexed(n,rows))])
        for label,seq in [('forward',ordered),('reversed',ordered[::-1])]:
            for i in range(28):
                lines.append([pid(n),label,i,*scores(ref,seq[i:]+seq[:i])])
        print(pid(n),len(rows),''.join(t['letter'] for t in rows)[:42],scores(ref,indexed(n,rows))[3::5])
    fields=['name','usable','initial','exact','same_attr_ignoring_name']
    out.mkdir(parents=True,exist_ok=False)
    write(out,'attributes.csv',['pin',*texts[681][0].keys()],
          ([pid(n),*row.values()] for n,rows in sorted(texts.items()) for row in rows))
    write(out,'comparators.csv',['pin','arrangement','rotate_left']+
          [k+'_'+f for k in ['five','other23','all'] for f in fields],lines)
    write(out,'paired.csv','index letter exception affirmation negation named_neg initial exact'.split(),
          ([i,a,int(i in FORECAST),x,y,b,int(x[1:2]==y[1:2] and a==b),int(x==y and a==b)]
           for i,((a,x),(b,y)) in enumerate(zip(ref,dest),1)))
    print("Observed",observed,"passes",observed[3]==5 and observed[-2]>=24)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
