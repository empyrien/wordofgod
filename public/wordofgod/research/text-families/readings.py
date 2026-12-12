"""Check digital readings and expose all ten gaps without exporting the corpus."""
from folios import HERE, texts, records, normalize, paragraphs, Path, argparse, csv
from collections import Counter
from difflib import SequenceMatcher
import json

def check(collection, doc):
    pages,p = texts(collection,doc)
    data = list(csv.DictReader((HERE/'gaps.csv').open()))
    keys={r[key] for r in data for key in ('bb','bh')} | {'BH03587','BH10972'}
    words={k:normalize(raw.decode("utf-8-sig")).split()
           for k,m,raw in records(collection) if k in keys}
    assert set(words)==keys
    sites=[]
    for r in data:
        pair=[]
        for author in ('bb','bh'):
            pos=int(r[author+'_gap_start'])-1
            n=int(r[author+'_gap_words'])
            seq=words[r[author]]
            pair.append((seq[pos-21:pos],seq[pos:pos+n],seq[pos+n:pos+n+21]))
        assert pair[0][0]==pair[1][0] and pair[0][2]==pair[1][2]
        sites.append([r['bb'],r['bh'],pair[0][1],pair[1][1]])
    def grams(k):
        w=words[k]
        return set(zip(*(w[j:] for j in range(7))))
    direct=len(grams('BH03587')&grams('BH10972'))
    # Chapter 50, paragraphs 1136–38. Chapter 53, paragraphs 1197–98.
    a,b=sum(p[1135:1138],[]),sum(p[1196:1198],[])
    matcher=SequenceMatcher(None,a,b,autojunk=False)
    changes=[[a[i:j],b[u:v]] for tag,i,j,u,v in matcher.get_opcodes() if tag!='equal']
    edits=SequenceMatcher(None,''.join(a),''.join(b),autojunk=False)
    letters=[[i+1,''.join(a)[i:j],''.join(b)[u:v]]
             for tag,i,j,u,v in edits.get_opcodes() if tag!='equal']
    cues=['يااهلالعرشاسمعواندائيمننقطةالباب','فانالنفسلامارةمننفسالشيطان',
          'وكلنفسقدحسبنا','يااهلالسجن']
    loc={c:dict(typed=[n for n,s in enumerate(pages,3) if c in s],
                pin=[n for n,w in enumerate(p,1) if c in ''.join(w)]) for c in cues}
    return dict(gaps=sites, direct_sevens=direct, locators=loc,
                pair=dict(words=[len(a),len(b)], matched=sum(x.size for x in matcher.get_matching_blocks()),
                          changes=changes, letters=[len(''.join(a)),len(''.join(b))], letter_changes=letters))

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('collection',type=Path)
    cli.add_argument('doc',type=Path)
    cli.add_argument('--create',action='store_true')
    args=cli.parse_args()
    result=check(args.collection,args.doc)
    print(result['direct_sevens'],result['pair'])
    name=HERE/'readings.json'
    if args.create:
        name.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    else:
        assert json.loads(name.read_text(encoding='utf-8'))==result
