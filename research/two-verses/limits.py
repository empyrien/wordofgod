"""Verify coverage from the original archive and repeat on record-wide windows."""
from pathlib import Path
from collections import Counter
from bisect import bisect_left
import csv,sys,json
from other import letters,clean,distance,GROUPS,entries
from full import scanner

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'number-readings'))
from prepare import get,forms,inv

def rows(root,raw,counts,bounds):
    meta={r['pin']:r for r in csv.DictReader((raw/'records.csv').open())}
    index={z[0]:z[2] for z in csv.reader((raw/'forms-index.tsv').open(),delimiter='\t',quoting=csv.QUOTE_NONE)}
    with (raw/'forms.tsv').open() as f,(raw/'records.tsv').open() as rec:
        for pin,ps in get(root):
            r=meta.pop(pin)
            line=rec.readline().split()
            assert pin==line[0] and int(line[4])==len(ps)==int(r['paragraphs'])
            k=5+len(ps)
            stops=list(map(int,line[5:k]))
            words=[]
            zero=False
            for j,p in enumerate(ps,1):
                z=f.readline().rstrip('\n').split('\t')
                t=forms(p)
                assert z[:2]==[pin,str(j)] and z[2:]==t
                assert inv.normalize(p).split()==[index[w] for w in line[k+1+len(words):k+1+stops[j-1]]]
                words.extend(map(letters,t))
                assert len(words)==stops[j-1]
                counts['all_paragraphs']+=1
                if not t:
                    zero=True
                    counts['empty_paragraphs']+=1
            if not ps:assert f.readline()=='\n'
            assert len(words)==int(r['words'])==int(line[k])==len(line)-k-1
            counts['works']+=1
            counts['words']+=len(words)
            counts['works_with_zero_token_paragraphs']+=int(zero)
            counts['no_words']+=int(not words)
            bounds[pin]=stops
            yield pin,words
        assert not f.readline() and not rec.readline() and not meta

def direct(queries,words):
    result={}
    for i,s in enumerate(queries):
        for u in range(len(words)):
            for v in range(u+1,len(words)+1):
                t=''.join(words[u:v])
                m=max(len(t),len(s))
                if 4*abs(len(t)-len(s))>m:continue
                d=distance(s,t)
                if 4*d<=m:
                    result['BB00675',i,u+1,v]=u+1,v,d,m
    return result

def run(binary,collection,raw,out):
    keys=[]
    queries=[]
    counts=Counter()
    for version in GROUPS:
        cells=entries(version)
        for i,(p,a) in enumerate(cells[:-1]):
            for kind,delta in [('poem',0),('displaced',2)]:
                u,b=cells[1+((i+delta)%(len(cells)-1))]
                keys.append((version,i+1,kind,p+'+'+u))
                queries.append(clean(a)+clean(b))
                counts['pairs_'+kind]+=1
                counts['short_'+kind]+=int(min(len(clean(a)),len(clean(b)))<14)
    selected={}
    bounds={}
    def data():
        for k,w in rows(collection,raw,counts,bounds):
            if k=='BB00675':selected[k]=w
            yield k,w
    result=scanner(binary,queries,data(),True)
    check={k:v for k,v in result.items() if k[0]=='BB00675'}
    assert direct(queries,selected['BB00675'])==check
    counts['direct_control_windows']=len(queries)*21*22//2
    assert len(selected['BB00675'])==21
    hits=[]
    for (k,i,x,y),(u,v,d,m) in sorted(result.items()):
        version,num,kind,location=keys[i]
        z=bounds[k]
        a,b=bisect_left(z,u),bisect_left(z,v)
        wu=u-(z[a-1] if a else 0)
        wv=v-(z[b-1] if b else 0)
        assert x==u and y==v
        counts['passing_'+kind]+=1
        counts['other_record']+=int(k!='BB00675')
        counts['across_paragraphs']+=int(a!=b)
        hits.append([k,version,num,kind,location,a+1,wu,b+1,wv,d,m])
    for r in csv.DictReader((HERE/'exhaustive/matches.csv').open()):
        assert [r['pin'],r['version'],int(r['cell']),r['arm'],r['location'],
                int(r['paragraph']),int(r['word_start']),int(r['paragraph']),
                int(r['word_end']),int(r['edits']),int(r['length'])] in hits
    out.mkdir()
    with (out/'windows.csv').open('x') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('pin version cell kind location p1 word1 p2 word2 edits letters'.split())
        w.writerows(hits)
    print(counts)
    (out/'counts.json').write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')

if __name__=='__main__':
    run(*map(Path,sys.argv[1:]))
