"""Verify the printed coordinates used in the comparison. Text only, no image OCR."""
import csv
from collections import Counter
import json
from pathlib import Path
import sys
import re

sys.dont_write_bytecode = True
from turn import HERE, inv, forms
from alternation import attach, WORDS

SPIRIT=forms('روح ارواح')
HEADS = ['فؤادك','عقلك','نفسك','جسمك']
DOWN = ['التسبيح','التحميد','التوحيد','التكبير']
UP = ['سبحانك اللهم','الحمد لله','لا اله الا الله','الله اكبر']
UP_POS = [22,26,30,36]
RIVERS = ['ماء','اللبن','الخمر','العسل']
HEAD_EXAMPLE='BB00247'
FILENAME='evidence.json'
PREDICTED = 'عقول اقرار بنبوت ودر'
POSITIONS = [(54,3),(54,6),(54,8),(54,12),(54,17),(54,23),(54,37),(54,54),(54,60),
             (54,70),(54,76),(55,2),(56,2),(57,2),(57,16),(58,2),(58,15),(59,2),(60,2)]


def address(ps,p,j,n=1):
    return ' '.join(ps[p-1][j-1:j-1+n])


def evidence(src):
    ps=src[HEAD_EXAMPLE]
    a=ps[69]
    assert a[16:19]==['فاجعل','الاول','الاخر']
    paired=[]
    for i,head in enumerate(HEADS):
        j=35+4*i
        assert address(ps,66,j)==head
        d,r=(65,17,30,21)[i],(90,35,19,29)[i]
        assert address(ps,66+i,d)==DOWN[i] and address(ps,66+i,r)==RIVERS[i]
        u=UP_POS[i]
        assert a[u-1]==HEADS[3-i] and address(ps,70,u+1,len(UP[i].split()))==UP[i]
        paired.append(dict(order=i+1,descent=[f'66.{j}',head,f'{66+i}.{d}',DOWN[i],f'{66+i}.{r}',RIVERS[i]],
                           ascent=[f'70.{u}',a[u-1],f'70.{u+1}',UP[i]]))
    assert address(ps,71,120,8)=='الاول هو واحد و الاخر واحد بثلث نقاط'
    prayer=src['BB00041']
    heads=[address(prayer,p,j) for p,j in POSITIONS]
    assert ''.join(s[0] for s in heads[:7])=='بسمالله'
    assert address(prayer,58,2,2)=='بانبساط رحمتك'
    assert address(prayer,54,46)=='شرفت'
    s=src['BB00001']
    actual=address(s,1192,39,4)
    matches=[int(x==y) for x,y in zip(actual.split(),PREDICTED.split(),strict=True)]
    assert matches==[0,1,1,0]
    attrs={}
    for pin in ('BH01697','BH00305'):
        p=2 if pin=='BH01697' else 3
        ws=src[pin][p-1]
        attrs[pin]={}
        for label,x in [('PI',ws),('attached',attach(ws))]:
            locs=[j for j,w in enumerate(x,1) if w in WORDS]
            if pin=='BH00305':
                locs=[j for j in locs if j<80]
            assert ''.join(WORDS[x[j-1]] for j in locs)=='ALALAL'
            item={'six':locs, 'heads_two_words_before':[x[j-3] for j in locs]}
            if pin=='BH01697':
                ids=[j-2 for j in locs[2:5]]
                item['three_heads']=ids
                item['identical_offsets']=[offset for offset in range(-7,0)
                        if len({x[j+offset-1] for j in ids})==1]
                item['parallel_heads']=[x[j-1] for j in [n-2 for n in locs]]
            attrs[pin][label]=item
    with (HERE/'faculties.csv').open(encoding='utf-8') as f:
        windows=list(csv.DictReader(f))
    for typ in ('0','1'):
        for span in (180,500):
            for code in ('BB','BH'):
                rows=[r for r in windows if r['PIN'].startswith(code) and r['PIN']!=HEAD_EXAMPLE
                      and r['plus_qalb']==typ and int(r['span'])<=span]
                within=[r for r in rows if r['cue']]
                right=[r for r in within if (r['order'],r['cue']) in [('1234','D'),('4321','U')]]
                # Ignore later windows outside the duration restriction.
                eligible={(r['PIN'],r['first']) for r in rows}
                pairs={k:sum(sum((r['PIN'],p) in eligible for p in r[k+'_later'].split())
                             for r in rows) for k in ('same','reversed')}
                print(code,'qalb='+typ,span,len(rows),len(within),len(right),pairs)
    return dict(turn=paired, prayer=[dict(coordinate=f'{p}.{j}',token=w) for (p,j),w in zip(POSITIONS,heads)],
                persian=dict(expected=PREDICTED,actual=actual,exact=matches,unspaced=''.join(actual.split())==''.join(PREDICTED.split())),
                particles=attrs)


def run(folder):
    more,src=[],{}
    for pin,_,raw in sorted(inv.records(folder),key=lambda x:x[0]):
        ps=[inv.normalize(p).split() for p in inv.paragraphs(raw)]
        if pin in ('BB00001','BB00041','BB00247','BH01697','BH00305'):
            src[pin]=ps
        ws=[w for p in ps for w in p]
        if not any('ذر' in w for w in ws):
            continue
        pos=[f'{p}.{i}' for p,words in enumerate(ps,1) for i in range(1,len(words)+1)]
        for j in range(len(ws)-1):
            if 'ذر' not in ws[j]:
                continue
            m=re.fullmatch('[وفب]?(?:ال)?ذر(.*)',ws[j])
            if m and (m[1] or ws[j+1]) in SPIRIT:
                n=j if m[1] else j+1
                more.append([pin,pos[j],pos[n],ws[j],m[1] or ws[n],' '.join(ws[n+1:n+5])])
    results=evidence(src)
    results['additional_spirit_heads']=more
    (HERE/FILENAME).write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(results['particles'])
    print('Spirit matches',Counter(r[0] for r in more))


if __name__=='__main__':
    run(Path(sys.argv[1]))
