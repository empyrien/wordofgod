"""Test ordered time phrases, independent tablets and an unpaired declaration."""
from pathlib import Path
import re, json, argparse, hashlib, sys
from collections import Counter
from itertools import accumulate
from bisect import bisect_right
sys.dont_write_bytecode = True
from audit import HERE, load, normalize, clean, LETTERS
from quotations import catalog

PHRASES = ['ازل القدم','قدم الازل','قدم الاقدم']
ENDINGS = 'الها فردا احدا صمدا حيا باقيا قيوما'.split()
NEEDLES = {
    'future': 'انني انا الله لا اله الا انا لاكونن في عز الازل الها مؤتلها',
    'glory': 'في عز الازل الها',
    'sanctity': 'في قدس القدم الها',
    'perpetuity': 'في سرمدوت السرمد',
    'child': 'من اراد ان يحفظ ولده',
    'pair': 'كنت في عز الازل الها مؤتلها انني انا الله لا اله الا انا لاكونن في عز الازل الها مؤتلها',
    'first': 'في ازل القدم الها فردا احدا صمدا حيا باقيا قيوما',
    'second': 'في قدم الاقدم ملكا سلطانا احدا ابدا وترا دائما قدوسا',
    'outside': 'في ظهر الظهور',
    'inside': 'في بطن البطون',
    'final_ia': 'يظهرون النار وهم في النور',
    'gold': 'ينقش عليه اية الاولي',
    'weekend': 'في كل الايام',
    'forever': 'في ازل الازال الها',
}
VERBS = ['كنت','تكون']
def equals(a,b):
    return sum(x==y for x,y in zip(a,b))


def directions(folder):
    db = catalog(folder)
    hair = {k for k,t in db.items() if k.startswith('BH') and 'Tablet of the Hair' in t['Title']}
    data = dict(tablets={},traces={e:[] for e in NEEDLES},pairs=[],singles=Counter(),phrases=PHRASES)
    for k,pars in load(folder):
        if not k.startswith(('BB','BH')):
            continue
        ns = [normalize(p) for p in pars]
        s = [p.replace(' ','').translate(LETTERS) for p in ns]
        starts = [0]+list(accumulate(map(len,s)))
        text = ''.join(s)
        number = lambda ix: bisect_right(starts,ix)
        for code,expr in NEEDLES.items():
            x = clean(expr)
            if x in text:
                data['traces'][code].extend([k,number(m.start())] for m in re.finditer(x,text))
        positions = [(m.start(),m.end(),j) for j,expr in enumerate(PHRASES)
                     for m in re.finditer(clean(expr),text)]
        positions.sort()
        for a,b,j in positions:
            data['singles'][k[:2]+str(j)] += 1
        if k in hair:
            data['tablets'][k]=[[number(a),j] for a,b,j in positions]
        if k=='BB00003':
            # Split at the repeated first-person introduction, retaining variants.
            statements=s[5314].split(clean('انني انا'))[1:]
            data['child']=[['past' if 'كنت' in u else 'future' if 'لاكونن' in u else 'other',u] for u in statements]
        if len(positions)<2:
            continue
        # Keep the original word separations after the exact substring.
        # Starts inside a larger word are noted below for manual rejection.
        tokens = ' '.join(ns).split()
        ends = list(accumulate(map(len,tokens)))
        def detail(i):
            a,b,j = positions[i]
            start = bisect_right(ends,a)
            after = bisect_right(ends,b-1)+1
            return dict(paragraph=number(a),letter=a+1,phrase=j,
                        before=tokens[max(0,start-6):start],after=tokens[after:after+7],
                        whole=(a==0 or a in ends) and b==ends[after-1],
                        control=[v for v in VERBS if v in text[max(0,a-18):a]])
        for i,(a,b,j) in enumerate(positions):
            for h in range(i+1,len(positions)):
                c,d,l = positions[h]
                if c-a>800:
                    break
                if {j,l}!={0,1} and not(k in hair and {j,l}=={0,2}):
                    continue
                A,B=detail(i),detail(h)
                x,y=A['after'],B['after']
                data['pairs'].append(dict(pin=k,first=A,second=B,distance=c-a,
                    same=equals(x,y),reverse=equals(x[::-1],y),
                    middle=equals(x[:1]+x[1:-1][::-1]+x[-1:],y),
                    predicted=equals(ENDINGS,y),rhyme=y[-1:]==ENDINGS[-1:]))
    return data


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    data = directions(args.folder)
    raw = (json.dumps(data,indent=1,ensure_ascii=False,sort_keys=True)+'\n').encode()
    dest = HERE/'phrases.json'
    if args.write:
        dest.write_bytes(raw)
    if dest.read_bytes()!=raw:
        raise ValueError('phrases.json differs')
    print(data['singles'],len(data['pairs']),len(data['child']))
    print(len(raw),hashlib.sha256(raw).hexdigest())
