"""Separately, the four number-only forecasts that may target writings of the Báb.
Also check the lengths of the listed partial copies for the letter after the other 220.
python3 -B numbered_extra.py RAW PREP DOUBLE_SIDE PAGE_SEEK OUT
"""
from numbered_match import books,read,write,origins,search,sys,Path,inventory,accumulate,defaultdict
from numbered_body import formulate,compare
from page_words import docs,locate,letters
from itertools import islice
from numbered_score import total


def rest(raw):
    for h,ps in inventory(raw):
        if h.startswith('BB')and ps:
            yield h,''.join(x[2]for x in ps),[(j,p,k)for j,(p,k,x)in zip(accumulate(len(z)for _,_,z in ps),ps)]


def run(raw,prep,ds,ps,out):
    bk=list(books(prep))
    refs=origins(bk,out)
    pri={k:v for k,v in refs.items()if any(x['arm']=='primary'for x in v)}
    sites={a['id']:a for q in pri.values()for a in q}
    sides=[]
    it=rest(raw)
    docs_n=0
    for batch in iter(lambda:list(islice(it,150)),[]):
        docs_n+=len(batch)
        by={h:t for h,t,e in batch}
        for q in search(batch,ds,pri):
            s=by[q['target']][q['a']:q['b']]
            sides.append(dict(**q,value=sites[q['id']]['value'],written=total(s)))
    print(docs_n,len(sides))
    write(out/'numbered-bab.csv',sides)
    b=list(compare(rest(raw),ps,formulate(bk)))
    write(out/'numbered-bab-bodies.csv',b)
    print([(q['id'],q['target'],q['first'],q['skip'],q['edits'])for q in b if q['accepted']])
    pars={int(p):z for l in (raw/'forms.tsv').open()if l.startswith('BH00092\t')
          for h,p,*w in [l.split()]if(z:=letters(''.join(w)))}
    work=''.join(pars.values())
    queries={'opening':work[:200],'close':work[-200:],**pars}
    comparisons=[]
    for vol,content in docs(prep,{15,26,27}):
        rows=[dict(volume=vol,**z)for z in locate(ps,content,queries)]
        comparisons.extend(rows)
        print(vol,[(t['pin'],t['first'],t['last'],t['ratio'])for t in rows
                   if t['pin']in ('opening','close')or(t['pass80']and t['n']>=150 and vol!=27)])
    write(out/'raised-parallels.csv',comparisons)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
