"""Bind the fixed procedure to the inventory. Python 3.12, standard library.
python3 -B study.py RAW OUT [BH|AB|enumeration|Paris ...]
"""
from pathlib import Path
from collections import Counter
import sys,json
import route

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'voices-in-letters'))
from panel import read,corpus,fold
sys.path.insert(0,str(HERE.parent/'nineteen-rivers'))
from paris import transcribed
COLS=('opening','closing_1','closing_2','closing_3')
ORIGINAL=route.TRADITION
PERSIAN=set(map(fold,'که را می است این آن از در'.split()))
MARKS=set('پچژگ')
SECOND=ORIGINAL.replace('واحد احد صمد','واحد صمد').replace('رووف مقسط','رووف مالک_الملک ذو_الجلال_والاکرام مقسط')
assert len(ORIGINAL.split())==97 and len(SECOND.split())==98


def lists(mode):
    if mode=='Paris':
        p,_=transcribed()
        return [(p[i],'','','') for i in range(1,362)]
    data=read(HERE.parent/'two-names/names.csv')
    assert [int(r['row']) for r in data]==list(range(1,362))
    return [tuple(fold(r[k]) for k in COLS) for r in data]


def source(raw,mode):
    author='AB' if mode=='AB' else 'BH'
    forms=lists(mode)
    catalog={r['PIN']:r['Language'] for r in read(raw/'catalog.csv')}
    lookup={}
    langs=Counter()
    tags=Counter()
    def items():
        for h,f,l,places,pars in corpus(raw,(author,)):
            w=[[fold(t) for t in p] for p in pars]
            if l not in ('ar','fa'):
                l={'Ara':'ar','Per':'fa'}.get(catalog[h])
                if l is None:
                    l='fa' if any(t in PERSIAN or not MARKS.isdisjoint(t) for p in w for t in p) else 'ar'
                    tags['marker_'+l]+=1
                else:tags['catalogue_'+l]+=1
            else:tags['classified_'+l]+=1
            langs[l]+=1
            lookup[h]=places
            yield h,f,l,w

    return author,forms,lookup,langs,tags,items


def run(raw,out,mode):
    author,forms,lookup,langs,tags,items=source(raw,mode)
    route.TRADITION=ORIGINAL
    lex=route.lexicon(forms)
    try:
        if mode=='enumeration':route.TRADITION=SECOND
        changed=len(lex.blocked^route.lexicon(forms).blocked)
        result=route.run(forms,items())
    finally:route.TRADITION=ORIGINAL
    result['data'].pop('seconds',None)
    result['input']=dict(corpus=author,language=langs,assignment=tags,vocabulary=len(lex.form),
                         traditional_links_changed=changed,links_blocked=len(lex.blocked))
    for group in ('readings','audit'):
        for d in result.get(group,[]):
            d.pop('text',None)
            d['inventory_paragraph']=lookup[d['work']][d['paragraph']]
            d['inventory_words']=[d['words'][0]+1,d['words'][1]]
            for step in d['route']:
                step['inventory_word']=step['word']+1
    (out/(mode+'.json')).write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    print(mode,result['verdict'],result['data'],len(result['readings']),flush=True)


def main(raw,out,*modes):
    out.mkdir(parents=True,exist_ok=True)
    for m in modes or ('BH','enumeration','Paris','AB'):
        assert m in ('BH','AB','enumeration','Paris')
        run(raw,out,m)


if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
