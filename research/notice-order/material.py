"""Build panel membership and masked descriptions. No scoring.
python3 -B material.py RAW OUT
"""
from collections import defaultdict,Counter
from pathlib import Path
import csv,json,re,sys
from itertools import accumulate
from typing import NamedTuple

HERE=Path(__file__).resolve().parent
PREV=HERE.parent/'notice-replies'
sys.path.insert(0,str(PREV))
from each import U,scan,extra
import agreement


def table(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def store(path,data):
    path.write_text(json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf8')


def written(raw,selected=None):
    paragraphs=defaultdict(dict)
    with (raw/'forms.tsv').open(encoding='utf8') as f:
        for line in f:
            h=line.partition('\t')[0]
            if not re.fullmatch('BH[0-9]+',h) or (selected is not None and h not in selected):continue
            p,n,*tokens=line.split()
            assert int(n) not in paragraphs[p]
            paragraphs[p][int(n)]=tokens
    return paragraphs


def words(raw):
    seq,spans={},{}
    for p,paras in written(raw).items():
        seq[p]=[]
        spans[p]={}
        for n,forms in sorted(paras.items()):
            a=len(seq[p])
            seq[p].extend(U.letters(t) for t in forms)
            spans[p][n]=(a,len(seq[p]))
    return seq,spans


class Slot(NamedTuple):
    panel:str
    host:str
    family:str
    target:str
    start:int
    stop:int
    left:int
    words:tuple
    body:tuple


def corpus(raw):
    fam={r['pin']:r['family'] for r in table(raw/'records.csv')}
    seq,spans=words(raw)
    earlier=table(PREV/'cases/inclusions.csv')
    ban={fam[r[key]] for r in earlier for key in ('report','block')}|{fam['BH00027'],fam['BH00139']}
    info=Counter()
    source=table(HERE.parent/'manuscript-extension/screen/queries.csv')
    blocks=defaultdict(list)
    for r in earlier:
        h,t=r['report'],r['block']
        if r['decision'] not in ('kept','earlier','host'):continue
        a,b=int(r['left']),int(r['right'])
        blocks['benchmark',h].append((a,b,t,tuple(seq[t])))
    for r in source:
        if r['shift']!='0':continue
        h=r['pin']
        info['transfer_source']+=1
        if fam[h] in ban:
            info['transfer_excluded_family']+=1
            continue
        a=spans[h][int(r['first'])][0]
        b=spans[h][int(r['last'])][1]-1
        assert U.STOP.fullmatch(seq[h][b])
        q=tuple(seq[h][a:b])
        assert len(q)==int(r['words']) and len(''.join(q))==int(r['letters'])
        blocks['transfer',h].append((a,b,h+'.'+r['first']+'-'+r['last'],q))
    panels={'benchmark':{},'transfer':{}}
    pools={p:{} for p in panels}
    used=set()
    for (panel,h),rows in sorted(blocks.items()):
        end=0
        group=[]
        for a,b,t,q in sorted(rows):
            assert 0<=a<b<=len(seq[h])
            prior=end
            end=max(end,b)
            if a<prior:
                info[panel+'_overlap']+=1
                continue
            if q in pools[panel]:
                info[panel+'_repeat']+=1
                if panel=='transfer':continue
            else:pools[panel][q]=t
            start=max(prior,a-60)
            for j in range(start,a):
                if U.STOP.fullmatch(seq[h][j]):start=j+1
            ctx=tuple(seq[h][start:a])
            assert all(ctx) and all(q)
            group.append(Slot(panel,h,fam[h],t,a,b,start,ctx,q))
        if len(group)<2:continue
        info[panel+'_reports']+=1
        if (panel,fam[h]) in used:
            info[panel+'_related']+=1
            if panel=='transfer':continue
        used.add((panel,fam[h]))
        panels[panel][h]=group
    for panel,byhost in panels.items():
        info[panel+'_unique_candidates']=len(pools[panel])
        info[panel+'_groups']=len(byhost)
        info[panel+'_slots']=sum(map(len,byhost.values()))
    assert info['transfer_source']==780 and info['benchmark_reports']==26
    assert len(seq) in (11659,11661),len(seq)
    return seq,spans,fam,panels,pools,info


def units(panels):
    for panel,groups in panels.items():
        seen=set()
        for h,g in sorted(groups.items()):
            main=int(g[0].family not in seen)
            seen.add(g[0].family)
            yield panel,h,g,main


def save(raw,out):
    seq,spans,fam,panels,pools,info=corpus(raw)
    rows=[]
    for p,h,g,main in units(panels):
        for i,r in enumerate(g,1):
            rows.append([p,h,r.family,main,i,r.left,r.start,r.stop,r.target,len(r.words),len(r.body)])
    out.mkdir()
    U.write(out,'slots.csv','panel host family primary slot from_word gap_start gap_end target context_words candidate_words',rows)
    store(out/'counts.json',info)
    print(dict(info),flush=True)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled.')
    save(*(Path(p) for p in sys.argv[1:]))
