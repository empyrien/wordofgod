"""Yusuf 1. Compare unfiltered inventory text, 34 and optionally two public HTML pages.
python3 -B yusuf.py BASE NEWER FURTHER_DOCS NEW_OUT [WEB_DIRECTORY]
WEB_DIRECTORY requires ola-y1.html and ola-y2.html. No private texts are saved.
"""
import csv
from difflib import SequenceMatcher
from hashlib import sha256
import html
import json
from pathlib import Path
import re
import sys
from forecast import U,HERE
from scan import typed_words
from current import inv,files


def compare(a,b):
    # Spans under a deterministic matching-block alignment. Not minimum edits.
    parts=[(i,j-i,k,l-k) for kind,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes()
           if kind!='equal']
    wide=sorted(parts,key=lambda row:-max(row[1],row[3]))
    return dict(letters=len(b),changes=len(parts),largest=wide[0],next_size=max(wide[1][1::2]))


def main(base,latest,docs,out,web=None):
    name='original-1.tar'
    h=json.loads((HERE.parent/'long-additions'/'current'/'hashes.json').read_text())
    assert sha256((latest/name).read_bytes()).hexdigest()==h[name]
    old,new=(next(b for f,b in files(folder,name,flag) if f=='BH00414.txt')
             for folder,flag in [(base,False),(latest,True)])
    assert old==new
    row=list(csv.DictReader((HERE/'further'/'forward'/'locations.csv').open()))[2]
    assert (row['pin'],row['v'],row['skip'])==('BH00414','34','0')
    record=next(r for r in csv.DictReader((HERE/'catalogue25f.tsv').open(),delimiter='\t') if r['volume']=='34')
    path=docs/record['name']
    assert sha256(path.read_bytes()).hexdigest()==record['sha256']
    words=typed_words(path.with_suffix('.docx'))
    a,b=int(row['wa']),int(row['wb'])
    def part(i,j):return ''.join(w for w,n,l in words[i:j])
    text=part(0,len(words))
    gap=part(a,b)
    short=part(a-20,a)+part(b,b+20)
    long=part(a-30,b+30)
    pars=[U.letters(s) for s in inv.paragraphs(old)]
    start='قداشرقت'
    pi=''.join(pars)
    assert pi.count(short)==1 and gap not in pi and len(gap)==66
    assert short in pars[6]+pars[7] and gap not in pars[6]
    assert 'ثماسترمانزلناهلك' in pars[13]
    source=pi[pi.index(start):]
    def body(t):
        left,right=source[:25],source[-25:]
        i=t.index(left)
        j=t.index(right,i)+len(right)
        body=t[i:j]
        assert body.count(long)==1 and short not in body
        return body
    def check(t):
        report=compare(source,t)
        first,n,second,m=report['largest']
        assert n==0 and m==66 and t[second:second+m]==gap
        return report
    data=dict(pin=row['pin'],sha256=sha256(old).hexdigest(),sources_equal=True,
              letters=len(source),from_word=a,until_word=b,page=words[a][1],
              flanks_20=len(short),flanks_30=len(long)-len(gap),inba34=check(body(text)))
    out.mkdir()
    (out/'comparison.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
    if web:
        bodies=[]
        for tag in ('ola-y1.html','ola-y2.html'):
            page=(web/tag).read_text(encoding='utf8').split('<script>window.__NUXT__')[0]
            t=U.letters(html.unescape(re.sub('<[^>]*>','',page)))
            bodies.append(body(t))
        assert bodies[0]==bodies[1]
        info=dict(two_bodies_identical=True,comparison=check(bodies[0]),
                  normalized_body_sha256=sha256(bodies[0].encode()).hexdigest())
        (out/'online.json').write_text(json.dumps(info,indent=2)+'\n')
        print(info)


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    main(*(Path(x) for x in sys.argv[1:]))
