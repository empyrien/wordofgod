"""Make a LOCAL temporary input, never publish it. python3 -B longrange_inputs.py RAW PRIVATE_FILE"""
import json
from sura_test import material,Design,key,Path,sys,inputs,t


def prepare(raw):
    vol,_,_=material(raw)
    d=Design(vol,key.KEY,99083,'counts')
    runs=[(d.where[r[0]]['volume'],d.where[r[0]]['lang'],
           [d.slot[i][1][d.slot[i][2]]for i in r])for r in d.run]
    needed={l for _,l,w in runs if len(w)>=16}
    assert len(runs)==477 and needed=={'ar'}
    seen=set()
    # Consult the full volume list, including entries beyond number 114.
    names,books,train,_=inputs(raw,False)
    for row in books:
        for item in row:
            if item:seen.update(t.shingles([t.fold(u) for p,w in item[3] for u in w if u]))
    bank={l:[] for l in needed}
    for h,f,l,ps in train:
        if not h.startswith('BH') or l not in needed:continue
        for pn,w in ps:
            q=[t.fold(x)for x in w if x]
            if len(q)<2 or t.dup(t.shingles(q),seen):continue
            bank[l].append(q)
    print([(l,len(bank[l]),sum(len(x)for x in bank[l]))for l in sorted(needed)])
    return dict(runs=runs,bank=bank)


if __name__=='__main__':
    data=prepare(Path(sys.argv[1]))
    with Path(sys.argv[2]).open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False)
