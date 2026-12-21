"""Ordered faculty windows in Arabic and Persian. Plans and limitations in reversal-plan.md."""
from collections import Counter
from pathlib import Path
import re
import csv
import sys

sys.dont_write_bytecode = True
from fours import HERE, inv, markers, AR_PREFIXES


def forms(terms):
    out={}
    for t in terms.split():
        for a in AR_PREFIXES:
            for art in ('','ال'):
                pad='ل' if art and a.endswith('ل') else art
                for suf in ('','ه','ها','هما','هم','هن','نا','ك','كم','كما','كن','ي','ا','تان','ين','هايش','هاي','ش','ت','م'):
                    out[a+pad+t+suf]=t
    return out


VOCAB = {}
for i,strings in enumerate(('فؤاد فواد افئده افئدة افيده','عقل عقول','نفس نفوس انفس','جسم جسد اجسام اجساد پيكر تن','قلب قلوب'),1):
    for w in forms(strings):
        assert w not in VOCAB or i==VOCAB[w]
        VOCAB[w]=i
# Imperative/verb scan is a second index, not part of the four-word window.
DESC= re.compile('نزول|تنزل|هبوط|نزل|منزول')
ASC= re.compile('صعود|تصعد|عروج|ارتقا|صعد')
A= re.compile(r'^[وفبكل]?(?:ال)?اول(?:ا|ي|ه|ها|ك|ي)?$')
Z= re.compile(r'^[وفبكل]?(?:ال)?اخر(?:ا|ي|ه|ها|ك)?$')
COMMAND=re.compile(r'جعل|صير|بدل|قدم|اخّر|رد|گردان|كنيد|بكن|قرار|بساز')


def qpoints(ws):
    for i,w in enumerate(ws):
        if A.fullmatch(w) or Z.fullmatch(w):
            counterpart = Z if A.fullmatch(w) else A
            for j in range(i+1,min(i+9,len(ws))):
                if counterpart.fullmatch(ws[j]):
                    near=' '.join(ws[max(0,i-5):min(len(ws),j+6)])
                    if COMMAND.search(near):
                        yield i,j,near
                    break


def candidates(ws,broad):
    runs=[]
    for i,w in enumerate(ws):
        label=VOCAB.get(w)
        if label==5 and broad:
            label=1
        if not label or label==5:
            continue
        if not runs or runs[-1][0]!=label:
            runs.append((label,[i]))
        else:
            runs[-1][1].append(i)
    for k in range(len(runs)-3):
        sub=runs[k:k+4]
        if len({d for d,_ in sub})<4:
            continue
        # Closest endpoints of runs make the conservative shortest span.
        ids=[sub[0][1][-1],sub[1][1][0],sub[2][1][0],sub[-1][1][0]]
        if ids[-1]-ids[0] >= 500:
            continue
        yield ''.join(str(d) for d,_ in sub),ids,[j for _,g in sub for j in g if ids[0]<=j<=ids[-1]]


def run(folder):
    rows, commands = [],[]
    for pin,_,b in sorted(inv.records(folder),key=lambda x:x[0]):
        ps=[inv.normalize(p).split() for p in inv.paragraphs(b)]
        ws=[w for p in ps for w in p]
        places=[f'{a}.{b}' for a,p in enumerate(ps,1) for b in range(1,len(p)+1)]
        cmd=list(qpoints(ws))
        for i,j,near in cmd:
            commands.append([pin,places[i],places[j],ws[i],ws[j],near])
        labelsets=[list(candidates(ws,b)) for b in (False,True)]
        if not any(labelsets):
            continue
        coords={x:i for i,x in enumerate(places)}
        acts=[(coords[f'{p}.{n}'],d,w) for p,n,g,d,w,_ in markers(ps,True) if g=='act']
        def display(ids):
            return ' '.join(places[k]+'='+ws[k] for k in ids)
        for broad,sets in enumerate(labelsets):
            for order,ids,span in sets:
                first,last=ids[0],ids[-1]
                cues=[(j,'D' if DESC.search(ws[j]) else 'U')
                      for j in range(max(0,first-75),first) if DESC.search(ws[j]) or ASC.search(ws[j])]
                nearby=[(i,d,w) for i,d,w in acts if first-75<=i<=last+75]
                prior=' '.join(places[i] for i,j,_ in cmd if first-75<=i and j<first)
                # Non-overlapping sets later in the same work, independent of cue.
                following=[(o,places[ix[0]]) for o,ix,_ in sets if ix[0]>last]
                row=[pin,broad,places[first],places[last],last-first+1,order,display(span),
                     cues[-1][1] if cues else '',display([j for j,_ in cues]),prior,
                     ' '.join(f'{places[i]}={d}:{w}' for i,d,w in nearby),
                     ' '.join(p for o,p in following if o==order[::-1]),
                     ' '.join(p for o,p in following if o==order)]
                rows.append(row)
    for file,header,data in [
        ('faculties','PIN plus_qalb first last span order words cue all_cues command nearby_acts reversed_later same_later',rows),
        ('first-last','PIN first second a b window',commands)]:
        with (HERE/(file+'.csv')).open('w',encoding='utf-8',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(data)
    for b in (0,1):
        for size in (180,500):
            print(b,size,Counter((x[0][:2],x[5]) for x in rows if x[1]==b and x[4]<=size and x[0]!='BB00247'))
    print('commands',Counter(x[0][:2] for x in commands))
    # Three subsequent faculty mentions in the descent are positional.
    # The first list precedes its cue, so this is only a calibration of
    # the word order, not of the prior-cue rule.
    assert any(x[0]=='BB00247' and x[2]=='66.35' and x[5]=='1234' for x in rows)
    assert any(x[0]=='BB00247' and x[2]=='70.22' and x[5]=='4321' and x[7]=='U' for x in rows)


if __name__=='__main__':
    run(Path(sys.argv[1]))
