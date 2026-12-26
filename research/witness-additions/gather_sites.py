"""Collapse review locations. Produce optional local transcriptions for visual comparison.
python3 -B gather_sites.py PRIVATE AUDIT [PRIVATE_NOTES]
"""
from pathlib import Path
from bisect import bisect_right
from collections import defaultdict,Counter
from itertools import groupby
import csv,sys,json,gzip,re
from hashlib import sha256

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'epistle-context'))
from typed import paras,letters


def read(file):
    with file.open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t' if file.suffix=='.tsv' else ','))


def write(file,fields,rows):
    with file.open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fields.split(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def merge(rows):
    pending=[]
    end=0
    for r in sorted(rows,key=lambda r:(int(r['union_word_begin']),int(r['union_word_end']))):
        u,v=int(r['union_word_begin']),int(r['union_word_end'])
        if u>=end and pending:
            yield pending
            pending=[]
        pending.append(r)
        end=max(end,v)
    if pending:yield pending


def locate(folder):
    rows=read(folder/'review.tsv')
    coord=defaultdict(list)
    for c in read(folder/'prep/coordinates.tsv'):
        coord[c['witness']].append((int(c['word_offset']),int(c['page']),int(c['paragraph'])))
    variants=defaultdict(list)
    for i,r in enumerate(rows,1):
        if r['review_priority']=='1':
            r['row']=i
            variants[r['witness']].append(r)
    prior=defaultdict(list)
    for tag,p in [('long','long-additions/screen'),('more','return-of-titles/further/forward')]:
        for i,r in enumerate(read(HERE.parent/p/'locations.csv'),1):
            prior[r['v']].append((int(r['wa']),int(r['wb']),r['pin'],f'{tag}-{i}'))
    for v in sorted(variants,key=lambda x:int(x)):
        def pos(n):
            return coord[v][bisect_right(coord[v],(n,10**8,10**8))-1][1:]
        for i,cluster in enumerate(merge(variants[v]),1):
            def unique(key):
                return '|'.join(sorted(set(s for r in cluster for s in r[key].split('|') if s)))
            best=min(cluster,key=lambda r:(-int(r['longest_corpus_uncovered']),-int(r['core_words']),int(r['seam_cost']),r['row']))
            a,b=int(best['core_word_begin']),int(best['core_word_end'])
            x=min(int(r['union_word_begin']) for r in cluster)
            y=max(int(r['union_word_end']) for r in cluster)
            earlier=[(pin,t) for p,q,pin,t in prior[v] if min(y,q)>max(x,p)]
            page1,para1=pos(a)
            page2,para2=pos(b-1)
            yield dict(site=f'V{int(v):02}-{i:02}',volume=v,records=unique('record'),families=unique('family'),
                       proposed='|'.join(str(r['row']) for r in cluster),rep=best['row'],pin=best['record'],
                       start=a,end=b,core=b-a,uncovered=int(best['longest_corpus_uncovered']),
                       earliest=x,latest=y,page1=page1,page2=page2,para1=para1,para2=para2,
                       partial_matches=unique('other_volume_refs'),prior='|'.join(t for pin,t in earlier),
                       prior_records='|'.join(sorted(set(pin for pin,t in earlier))))


def doc_words(doc):
    for p in paras(doc):
        m=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',p)
        if m:p=p[m.end():]
        yield from (t for t in p.split() if letters(t))


def notes(folder,locations,path):
    docs={r['witness']:r for r in read(folder/'prep/witness-manifest.tsv')}
    with path.open('w',encoding='utf8') as f:
        for v,gg in groupby(locations,key=lambda s:s['volume']):
            words=list(doc_words(Path(docs[v]['docx'])))
            assert len(words)==int(docs[v]['words'])
            for r in gg:
                a,b=r['start'],r['end']
                print(r['site'],r['pin'],r['page1'],r['para1'],r['uncovered'],r['partial_matches'] or '-',r['prior'] or '-',
                      ' '.join(words[a-12:a]),'|',' '.join(words[a:b]),'|',' '.join(words[b:b+12]),file=f)


def main(folder,out,private=None):
    out.mkdir(exist_ok=True)
    sites=list(locate(folder))
    write(out/'sites.csv',' '.join(sites[0]),sites)
    (out/'review.tsv').write_bytes((folder/'review.tsv').read_bytes())
    (out/'counts.json').write_bytes((folder/'reductions/counts.json').read_bytes())
    for source in ('leads.tsv','reductions/gates.csv'):
        file=folder/source
        with (out/(file.name+'.gz')).open('wb') as fh,gzip.GzipFile(filename='',mode='wb',fileobj=fh,mtime=0) as target:
            target.write(file.read_bytes())
    if private:notes(folder,sites,private)
    print(len(sites),Counter((s['pin'][:2],bool(s['prior']),bool(s['partial_matches'])) for s in sites))


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
