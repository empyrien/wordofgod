"""Reproduce the masked reading pilot from the public coordinates and marks.
python3 -B ratings.py DATA [RAW PRIVATE]
With both optional arguments, reconstruct the prompts and verify the rating import.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import json,re,sys,csv
from sample import stair,load,write


def rows(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def collect(private,r,groups):
    ordered=sorted(sorted(v) for v in groups.values())
    for i,cards in enumerate(ordered,1):
        for j,k in enumerate(cards,1):
            tag='sread%02d%d'%(i,j)
            request=private/tag/'task.txt'
            content=request.read_text()
            assert content.startswith(r['criterion']+'\n')
            assert content.count('\n\n')==1
            assert content.split('\n\n')[1]==r['cards'][k]['text']+'\n'
            reply=json.loads((private/tag/'review.json').read_text())
            assert not reply.get('is_error')
            plain=reply['result'].strip()
            lines=plain.splitlines()
            assert re.fullmatch('[01]',lines[-1]) and len(lines)>=2
            yield dict(job=tag,card=k,mark=lines[-1],lines=len(lines),
                       prompt=sha256(request.read_bytes()).hexdigest(),
                       answer=sha256(plain.encode()).hexdigest())


def run(out,raw=None,private=None):
    kk=rows(out/'shorter-key.csv')
    key={v['card']:(int(v['block']),v['order']) for v in kk}
    info=rows(out/'shorter-blocks.csv')
    blocks={int(b['block']):dict(author=b['id'][:2],lang=b['lang']) for b in info if b['use']=='read_now'}
    groups=defaultdict(list)
    for k,(n,order) in key.items():groups[n].append(k)
    assert set(groups)==set(blocks) and len(key)==len(kk)==len(blocks)*7
    orders=(*stair.ORDERS,stair.AS_WRITTEN)
    for cards in groups.values():
        assert sorted(key[k][1] for k in cards)==sorted(orders)
    cut=dict(key=key,blocks=blocks)
    dest=out/'ratings.csv'
    if raw:
        stair.ROW_MIN=6
        stair.PIECE_MIN=1
        u,_=load(raw)
        r=stair.run(u.values())
        assert key==r['key']
        for k,b in blocks.items():assert all(r['blocks'][k][a]==v for a,v in b.items())
        ratings=list(collect(private,r,groups))
        write(dest,' '.join(ratings[0]),ratings)
    marks=rows(dest)
    p={a['card']:[int(a['mark'])] for a in marks}
    assert len(p)==len(marks) and key.keys()==p.keys() and all(x in ([0],[1]) for x in p.values())
    scores={}
    table=[]
    for lang in (None,'ar','fa','mixed'):
        lab=lang or 'all'
        scores[lab]=g=stair.score(cut,p,lang)
        if raw:assert g==stair.score(r,p,lang)
        for pop in ('BB+BH','AB'):
            counts=Counter()
            for c,(k,z) in key.items():
                b=blocks[k]
                if (b['author']=='AB')==(pop=='AB') and lang in (None,b['lang']):
                    counts[z]+=p[c][0]
            n=g[pop]['families']
            assert all(counts[o]/max(1,n)==g[pop]['pass_rate'][o] for o in orders)
            table.append(dict(lang=lab,group=pop,n=n,**{o:counts[o] for o in orders},
                         excess=round(g[pop]['excess'],6),decision=g['verdict'] if n else 'empty'))
    write(out/'marks.csv',' '.join(table[0]),table)
    (out/'ratings.json').write_text(json.dumps(scores,sort_keys=True,indent=2)+'\n')
    print((out/'marks.csv').read_text())


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
