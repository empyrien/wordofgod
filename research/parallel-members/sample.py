"""Run Claude's study without revealing text or using the reserved half.
python3 -B sample.py RAW OUT [PRIVATE]
"""
from pathlib import Path
import sys,json
from collections import Counter
import stair

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'voices-in-letters'))
from panel import corpus,fold,write


def load(raw):
    units={}
    spans={}
    for h,f,l,a,p in corpus(raw,('BB','BH','AB')):
        if l not in ('ar','fa'):l='mixed'
        w=[[sys.intern(fold(t)) for t in row] for row in p]
        units[h]=(h,f,l,w)
        spans[h]=a
    return units,spans


def screen(u,offsets,out,mode):
    r=stair.run(u.values())
    counts=r['counts']
    work=Counter(k[:2] for k in u)
    words=Counter()
    blanks=Counter()
    for k,z in u.items():
        words[k[:2]]+=sum(map(len,z[3]))
        blanks[k[:2]]+=sum(row.count('') for row in z[3])
        assert r['by_work'][k].get('series_examined',0)==sum(max(0,v-2) for v in
                  Counter(w for row in z[3] for w in row).values())
    tab=[]
    strata=Counter()
    for i,b in enumerate(r['blocks']):
        h=b['work']
        strata[h[:2],b['lang'],b.get('use',b['status'])]+=1
        spans={}
        for key,d in b['readings'].items():
            expected=[]
            places=[]
            for p,s,e in d['spans']:
                assert 0<=s<e<=len(u[h][3][p])
                places.append(f'{offsets[h][p]}.{s+1}-{e}')
                expected.append(' '.join(u[h][3][p][s:e]))
            if d['parts']:assert expected==d['parts']
            spans[key]=' '.join(places)
        tab.append(dict(block=i,id=h,family=b['family'],lang=b['lang'],
                  opener=int(b['opener_heads_paragraphs']),frequency=round(b['chance'],10),
                  status=b['status'],use=b.get('use',''),**spans))
    meta=dict(counts=counts,works=work,words=words,empty_folded_words=blanks,
              statuses={'/'.join(k):n for k,n in strata.items()})
    (out/(mode+'.json')).write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')
    key=[dict(card=s,packet=v['packet'],block=r['key'][s][0],order=r['key'][s][1]) for s,v in r['cards'].items()]
    assert len(key)==7*sum(v.get('read_now',0) for v in counts.values())
    for name,rows in [('blocks',tab),('key',key)]:
        if rows:write(out/(mode+'-'+name+'.csv'),' '.join(rows[0]),rows)
    print(mode,counts,blanks,flush=True)
    return r


def main(raw,out,private=None):
    print(stair.selftest(),flush=True)
    u,offsets=load(raw)
    out.mkdir(parents=True,exist_ok=True)
    r=screen(u,offsets,out,'initial')
    if sum(r['counts'][a].get('read_now',0) for a in ('BB','BH'))<300:
        stair.ROW_MIN=6
        stair.PIECE_MIN=1
        r=screen(u,offsets,out,'shorter')
    if private:
        private.mkdir(exist_ok=True,parents=True)
        for card,c in r['cards'].items():
            (private/(card+'.txt')).write_text(r['criterion']+'\n\n'+c['text']+'\n')


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
