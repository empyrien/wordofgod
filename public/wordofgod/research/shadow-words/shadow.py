"""Count word substitutions and inspect all crossings of the two terms."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import sys,json,re
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'quotation-windows'))
from windows import records,normalize,paragraphs,QHASH
sys.path.insert(0,str(HERE.parent/'fourteen'))
from counts import ABC,abjad


def qwords(path):
    buf=path.read_bytes()
    assert sha256(buf).hexdigest()==QHASH
    return Counter(word for surah in json.loads(buf) for v in surah['verses']
                   for word in normalize(v['text'].replace('ۥ','').replace('ۦ','')).split())


def possibilities(x,delta,d):
    y=abjad(x)+delta
    words=sorted({x[:i]+c+x[i+1:] for i,a in enumerate(x) for c in ABC if abjad(c)-abjad(a)==delta})
    def strip(w):
        return w[2:] if w.startswith('ال') else w
    # Strip only the literal article. Report all matches, including clitic forms.
    all_forms=sorted({strip(w) for w in d if abjad(strip(w))==y})
    return dict(start=x,delta=delta,goal=y,edits={w:[d[w],d['ال'+w]] for w in words},
                unconstrained=all_forms)


def test(f,q):
    d=qwords(q)
    checks=[possibilities(x,n,d) for x in ('رحيم','نور') for n in (-5,5)]
    pairs=[];freq=Counter()
    expr=re.compile(r'(?:(?:[وفبكل]?ال)|[وفبكل]|لل)?(رجيم|رحيم)$')
    for k,m,raw in records(f):
        freq[k[:2]]+=1
        for i,p in enumerate(paragraphs(raw),1):
            s=normalize(p)
            if 'رجيم' not in s and 'رحيم' not in s:continue
            hits=[(j,h[1]) for j,w in enumerate(s.split(),1) if (h:=expr.fullmatch(w))]
            for j,w in hits:freq[k[:2]+'_'+w]+=1
            for j,w in hits:
                for l,t in hits:
                    if w=='رجيم' and t=='رحيم' and abs(j-l)<=40:
                        pairs.append([k,i,j,l])
    sums={w:abjad(w) for w in ('نور','نار','باب','رحيم','رجيم','كنفيكون','لله','للله','ق')}
    assert sums['نور']==sums['كنفيكون']+4*sums['باب']==sums['نار']+sums['باب']
    return dict(checks=checks,occurrences=freq,proximity=sorted(pairs),values=sums)


if __name__=='__main__':
    out=test(Path(sys.argv[1]),Path(sys.argv[2]))
    path=HERE/'checks.json'
    print(json.dumps(out,ensure_ascii=False))
    if '--create' in sys.argv:
        with path.open('x') as h:h.write(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    else:assert json.loads(path.read_text())==out
