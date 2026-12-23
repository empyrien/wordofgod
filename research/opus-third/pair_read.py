"""Pair continuations while preserving every short local phrase. See both-sides-plan.md.
python3 -B pair_read.py make trial/both1 OUT
python3 -B pair_read.py score trial/both1 OUT trial/readings RESULT.json
"""
from pathlib import Path
from collections import Counter
import csv
import sys
import packet as p
from order_check import put,load,digest,encoded

PANELS=['bind-1','bind-2']
HEAD=['item','pair','recognition','relation','evidence']
ASK="""# Two beginnings, two endings

You have {n} independent cases in Arabic and Persian. In each, there are two beginnings, one middle shown once that goes after either beginning, and two endings. The fragments may start or end inside a sentence. Each beginning is to be followed by the ENTIRE common middle and then one ending. Use both endings exactly once. Words within a part must remain in the printed order. Vowels and punctuation have been removed.

Choose the pairing that makes better continuous sense across the shared words. For example, a pronoun or the subject of a clause may connect one beginning to one ending. Test both beginnings, not just one of them. A familiar formula in the common part on its own cannot distinguish the choices. Use your own reading of the words provided. Do not search or consult any references or other readers.

Give only UTF-8 CSV with the exact header shown at the end and one row per case in the order given. Double-quote all data cells. No lines within cells, fences, or prose outside the CSV. Give these fields.

* item as shown
* pair as AX if A goes with X and B with Y, AY if A goes with Y and B with X, equal if both work equally well, or uncertain if you cannot tell
* recognition as yes if you recognize the particular passages, no otherwise
* relation as grammar, sense, recognition, or none for the main basis for your decision
* evidence in brief English. Identify a specific relationship spanning the common middle, or explain why you cannot decide. Do not supply additional words to force a match.
"""


def sample(source):
    a=load(source/'early.json')+load(source/'calibration.json')
    return {r['id']:r for r in a if not r['excluded']}


def panel(name,s):
    def key(q,tag):
        return digest(f'both-sides-1/{name}/{tag}/{q}'.encode())
    records={}
    blocks=[]
    for i,q in enumerate(sorted(s,key=lambda q:key(q,'item')),1):
        a=int(key(q,'left')[-1],16)%2
        x=int(key(q,'right')[-1],16)%2
        tag='T%03d'%i
        show=s[q]['shown']
        assert show['common'] and show['middle'][0]==show['middle'][1]
        parts=[show['left'][a],show['left'][1-a],show['middle'][0],show['right'][x],show['right'][1-x]]
        out='\n\n'.join(label+'\n\n'+' '.join(data) for label,data in zip(('A','B','Middle','X','Y'),parts))
        blocks.append((tag,out))
        records[tag]=dict(id=q,left=a,right=x,answer='AX' if a==x else 'AY')
    prompt=p.page(ASK,blocks)+b'\nAnswer sheet\n\n'+p.sheet(HEAD,list(records))
    p.masked({name+'.md':prompt})
    return records,prompt


def make(source,out):
    s=sample(source)
    sheets={name:panel(name,s) for name in PANELS}
    out.mkdir(exist_ok=False)
    key={}
    for name,(records,prompt) in sheets.items():
        put(out/(name+'.txt'),prompt)
        key[name]=dict(items=records,sha256=digest(prompt))
    put(out/'key.json',encoded(key))


def score(source,out,answers,result):
    s=sample(source)
    key=load(out/'key.json')
    entries={q:dict(kind=r['kind'],measure=r['measure']['verdict'],responses=[]) for q,r in s.items()}
    fingerprints={}
    for name in PANELS:
        records,prompt=panel(name,s)
        assert records==key[name]['items'] and digest(prompt)==key[name]['sha256']
        assert prompt==(out/(name+'.txt')).read_bytes()
        path=answers/(name+'.csv')
        fingerprints[name]=digest(path.read_bytes())
        with path.open(encoding="utf-8") as f:
            reader=csv.DictReader(f)
            assert reader.fieldnames==HEAD
            rows=list(reader)
        assert [a['item'] for a in rows]==list(records)
        for r in rows:
            z=records[r['item']]
            assert r['recognition'] in ('yes','no') and r['evidence']
            assert r['pair'] in ('AX','AY','equal','uncertain')
            assert r['relation'] in ('grammar','sense','recognition','none')
            preference=('original' if z['answer']==r['pair'] else 'crossed') if r['pair'] in ('AX','AY') else r['pair']
            entries[z['id']]['responses'].append(dict(panel=name,item=r['item'],verdict=preference,
                                                     recognition=r['recognition'],relation=r['relation']))
    agg={}
    for kind in sorted({r['kind'] for r in s.values()}):
        values=[r for r in entries.values() if r['kind']==kind]
        full=[r for r in values if all(x['verdict']=='original' for x in r['responses'])]
        no_recall=lambda r:all(x['recognition']=='no' for x in r['responses'])
        agg[kind]={'items':len(values),'original_both':len(full),
                   'crossed_both':sum(all(x['verdict']=='crossed' for x in r['responses']) for r in values),
                   'recognized_either':sum(not no_recall(r) for r in values),
                   'original_both_without_recognition':sum(no_recall(r) for r in full),
                   'by_panel':{n:Counter(r['responses'][i]['verdict'] for r in values) for i,n in enumerate(PANELS)},
                   'measure':Counter(r['measure'] for r in values)}
    n=agg['calibration']['items']
    status='insufficient' if n<8 else ('passes' if 4*agg['calibration']['original_both']>=3*n else 'fails')
    put(result,encoded(dict(items=entries,counts=agg,calibration=status,inputs=fingerprints)))
    print(agg,status)


if __name__=='__main__':
    {'make':make,'score':score}[sys.argv[1]](*(Path(z) for z in sys.argv[2:]))
