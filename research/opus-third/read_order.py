"""A question about the sequence, independent of the attribution. See read-in-order-plan.md."""
from pathlib import Path
from collections import Counter,defaultdict
import csv
import sys
import packet as p
from order_check import VERSIONS, load, encoded, put, digest


SHEETS=[f'read-{i}' for i in range(1,7)]
FIELDS=['item','coherent','point','recognition','gloss','link']
ASK="""# Can these words be read in this order?

Read these {n} independent passages of Arabic or Persian exactly as printed. Some may have parts out of order. Their proportions are unknown. Work alone with no tools or outside references.

For each, is there a grammatical reading that makes connected sense in THIS order? The topic or source may stay the same even when the order is wrong. Do not credit a remembered original, an arrangement that works in a different order, or a series of plausible fragments with no intelligible connection. No transposing, discarding, silently changing or inserting words inside the passage. Ordinary idiomatic ellipsis licensed by the syntax is allowed. Diacritics and punctuation are omitted. A sentence may start or end outside the extract. A thought may conclude and another begin in the middle. Judge the internal connections. Do not require a period at either end.

Return a UTF-8 CSV with the supplied header and one row per passage, in the order given. Double-quote each data cell, doubling an internal double quote. No newlines inside cells, code fences or text outside the CSV. Report these fields.

* item as on the sheet
* coherent as yes, no or uncertain
* point as a single decimal word number identifying the clearest internal difficulty for no or uncertain, left empty for yes
* recognition as yes if you recognize the wording or an underlying passage and no otherwise
* gloss as a brief literal English rendering, preserving the clause order and leaving the ends open. Show any broken connections with a slash.
* link as a short description of a concrete syntactic or semantic connection across the middle, or of what breaks and why. Give the evidence from these words alone.
"""


def sample(root):
    path=root/'order1'/'orders.json'
    orders=load(path)
    source=root/'keys1'/'key.json'
    assert digest(source.read_bytes())==orders['base key']
    keys=load(source)['items']
    data={}
    for q,rec in keys.items():
        rows=rec['rows']
        data[q]={}
        for v,nums in orders['items'][q]['base written word numbers'].items():
            assert sorted(nums)==list(range(1,len(rows)+1))
            data[q][v]=[rows[j-1] for j in nums]
        assert len(set(p.line(rows) for rows in data[q].values()))==len(VERSIONS)==3
    assert len(data)==14
    for panel,entry in orders['panels'].items():
        txt=(root/'order1'/'questions'/(panel+'.md')).read_text()
        for item,(q,v) in entry['items'].items():
            assert f"## {item}\n\n"+p.numbered(data[q][v])+"\n" in txt
    return keys,data,digest(path.read_bytes())


def assignment(codes,seed):
    def shuffle(items,label):
        return sorted(items,key=lambda k:digest(f'{seed}/sequence/{label}/{k}'.encode()))
    result={}
    for g in [0,1]:
        # Latin square per 3 items, independently permuted each time. The last block has 2.
        ordering=shuffle(sorted(codes),f'base{g}')
        series=[]
        for i in range(0,len(ordering),3):
            seq=shuffle(VERSIONS,f'versions{g}-{i}')
            for pos in range(3):
                series.append(seq[pos:]+seq[:pos])
        for i,name in enumerate(SHEETS[3*g:3*g+3]):
            labels=shuffle([f'S{n:03d}' for n in range(1,15)],name+'-labels')
            x={t:(q,series[j][i]) for j,(t,q) in enumerate(zip(labels,ordering))}
            result[name]={t:x[t] for t in shuffle(labels,name+'-order')}
            assert sorted(Counter(v for q,v in x.values()).values())==[4,5,5]
    assert Counter(qv for items in result.values() for qv in items.values())==Counter(
        {(q,v):2 for q in codes for v in VERSIONS})
    return result


def make(root,folder):
    _,data,seed=sample(root)
    panels=assignment(data,seed)
    files={}
    for panel,items in panels.items():
        blocks=[(label,p.numbered(data[q][v])) for label,(q,v) in items.items()]
        files[panel+'.txt']=p.page(ASK,blocks)+b'\nAnswer sheet\n\n'+p.sheet(FIELDS,list(items))
    p.masked({Path(k).stem+'.md':v for k,v in files.items()})
    folder.mkdir(exist_ok=False)
    for name,content in files.items():
        put(folder/name,content)
    key={'orders':seed,'items':panels,'order':{k:list(v) for k,v in panels.items()},
         'hashes':{k:digest(v) for k,v in files.items()}}
    put(folder/'key.json',encoded(key))


def validate(s,rows):
    if s['coherent'] not in ('yes','no','uncertain') or s['recognition'] not in ('yes','no'):
        return False
    if not s['gloss'] or not s['link'] or None in s:
        return False
    return s['point']=='' if s['coherent']=='yes' else s['point'].isdecimal() and 1<=int(s['point'])<=len(rows)


def score(root,folder,sheets,out):
    keys,data,seed=sample(root)
    k=load(folder/'key.json')
    assert k['orders']==seed
    pair=defaultdict(lambda:defaultdict(list))
    inputs={}
    for panel in SHEETS:
        assert k['hashes'][panel+'.txt']==digest((folder/(panel+'.txt')).read_bytes())
        source=sheets/(panel+'.csv')
        inputs[panel]=digest(source.read_bytes())
        with source.open(encoding='utf8') as f:
            reader=csv.DictReader(f)
            assert reader.fieldnames==FIELDS
            records=list(reader)
        ids=[r['item'] for r in records]
        assert len(ids)==len(set(ids)) and set(ids)<=set(k['items'][panel])
        by={r['item']:r for r in records}
        for label,(q,v) in k['items'][panel].items():
            rec=by.get(label)
            good=bool(rec and validate(rec,data[q][v]))
            pair[q][v].append(dict(sheet=panel,id=label,valid=good,
                                    rating=rec.get('coherent') if good else 'invalid',yes=good and rec["coherent"]=="yes",point=rec.get('point') if rec else None,
                                    recognized=not good or rec["recognition"]=="yes"))
    previous=load(root/'keys1'/'recovered.json')['items']
    details={}
    for q in sorted(pair):
        info=details[q]={'kind':keys[q]['kind'],'previous':previous.get(q)}
        for v in VERSIONS:
            a,b=pair[q][v]
            info[v]=dict(passed=a['yes'] and b['yes'],agree=a['valid'] and b['valid'] and a['rating']==b['rating'],
                         recognized=a['recognized'] or b['recognized'],answers=[a,b])
    agg={}
    for kind in ('ordinary','new','false'):
        cases=[r for r in details.values() if r['kind']==kind]
        agg[kind]={'n':len(cases)}
        for v in VERSIONS:
            d={m:sum(r[v][m] for r in cases) for m in ('passed','recognized','agree')}
            d['unrecognized pass']=sum(r[v]['passed'] and not r[v]['recognized'] for r in cases)
            if v!='given':
                margins=[r['given']['passed']-r[v]['passed'] for r in cases]
                d.update(wins=margins.count(1),losses=margins.count(-1),ties=margins.count(0),excess=sum(margins))
            agg[kind][v]=d
    ok=agg['ordinary']['given']['passed']>=6 and agg['ordinary']['blocks']['excess']>=4
    flags=[q for q,r in details.items() if ok and r['kind']=='new' and r['given']['passed']
           and not any(r[v]['passed'] for v in VERSIONS[1:]) and r['previous'] and r['previous']['same statement'] is True]
    put(out,encoded({'items':details,'totals':agg,'sensitive':ok,'review':flags,'inputs':inputs}))
    print(agg,ok,flags)


if __name__=='__main__':
    {'make':make,'score':score}[sys.argv[1]](*(Path(a) for a in sys.argv[2:]))
