"""Compare two attested changes and locate the parallel sequence.
python3 -B eye_repair.py RAW OUT PRIVATE [deck|search|judge]
"""
import sys,re
from collections import Counter,defaultdict
from pathlib import Path
from parallel_read import read,write,normalize,digest
from two_tracks_middle import QUESTION


def hkey(*s):return digest('.'.join(['27156',*s]))


def restore(w,kind):
    assert len(w)==35
    assert w[20].startswith('صاعب') and w[22]=='الكهف' and w[24]=='الند' and w[34]=='بالبيت'
    first='صاحبة ولا ولدا انت العدة عند العدد والرجاء والمعتمد'.split()
    second='السند يا قل هو الله احد اسألك بوالد و ما ولد و'.split()
    u=list(w)
    if kind in ['late','both']:u[24:34]=list(map(normalize,second))
    if kind in ['line','both']:u[20:21]=list(map(normalize,first))
    return u


def deck(raw,out,local):
    lines={}
    for j in range(1,7):
        for l in (local/f'flanks{j}.txt').read_text().strip().splitlines()[2:]:
            item,*w=l.split()
            lines[item]=w
    meta=read(out/'two-context-deck.csv')
    assert len(lines)==len(meta)==90
    assert all(digest(' '.join(lines[r['item']]))==r['sha256']for r in meta)
    grade={r['item']:r['label']for r in read(out/'two-context-blind.csv')}
    opts=[r for r in meta if r['panel']=='BB-ar' and r['item']!='K67']
    opts.sort(key=lambda r:(abs(35-len(lines[r['item']])),r['item']))
    sel=[r for r in opts if r['kind']=='natural'][:5]+[
         r for r in opts if r['kind']!='natural'and grade[r['item']]=='D'][:9]
    assert len(sel)==14
    variants=['original','line','late','both']
    rows=[]
    for batch,kind in enumerate(sorted(variants,key=hkey),1):
        trial=[(r['item'],'intact' if r['kind']=='natural'else 'changed',lines[r['item']])for r in sel]
        trial.append(('K67',kind,restore(lines['K67'],kind)))
        texts=[]
        for i,(old,role,w)in enumerate(sorted(trial,key=lambda t:hkey(kind,t[0])),1):
            item=f'U{(batch-1)*15+i:02}'
            rows.append(dict(batch=batch,item=item,prior=old,role=role,n=len(w),sha256=digest(' '.join(w))))
            texts.append(item+' '+' '.join(w))
        (local/f'change{batch}.txt').write_text(QUESTION.replace('M01','U01')+'\n\n'+'\n'.join(texts)+'\n')
    write(out/'eye-repair-deck.csv',rows)


def search(raw,out,local):
    fam={r['pin']:r['family']for r in read(raw/'records.csv')}
    keys={'call':'يا قل هو الله احد','through':'يا قل هو الله احد اسألك بوالد و ما ولد',
          'bare':'كهف يا سند','article':'الكهف و السند'}
    q={k:list(map(normalize,s.split()))for k,s in keys.items()}
    lit={k:''.join(w)for k,w in q.items()}
    total=Counter();sites=[];works=set()
    with (raw/'forms.tsv').open()as f:
        for l in f:
            if not l.strip():continue
            h,p,*x=l.split();u=list(map(normalize,x))
            works.add(h)
            total['paragraphs']+=1;total['words']+=len(u)
            z=''.join(u)
            if not any(s in z for s in lit.values())and not(('كهف'in z and 'سند'in z)):continue
            def add(key,how,i,k):
                sites.append(dict(pin=h,family=fam[h],p=p,key=key,unit=how,first=i+1,last=i+k))
            for name,v in q.items():
                size=len(v);slots={i for i in range(len(u)-size+1)if u[i:i+size]==v}
                for i in sorted(slots):add(name,'words',i,size)
                t=lit[name]
                for o in re.finditer('(?='+t+')',z):add(name,'letters',o.start(),len(t))
            for i in range(len(u)-2):
                if u[i] in ('كهف','الكهف')and u[i+2]in ('سند','السند')and u[i+1]:
                    add('nouns','words',i,3)
    print(total,'works with text',len(works),'metadata',len(fam))
    write(out/'eye-matches.csv',sites)
    print(Counter((v['key'],v['unit'])for v in sites))


def judge(raw,out,local):
    meta=read(out/'eye-repair-deck.csv');grades=read(out/'eye-repair-blind.csv')
    assert Counter(r['item']for r in meta)==Counter(r['item']for r in grades)
    marks={r['item']:r['label']for r in grades}
    output=[]
    for z in range(1,5):
        trial=[r for r in meta if int(r['batch'])==z]
        target,=[r for r in trial if r['prior']=='K67']
        score=lambda k:sum(marks[q['item']]=='C' for q in trial if q['role']==k)
        output.append(dict(batch=z,version=target['role'],target=marks[target['item']],intact=score('intact'),changed=score('changed')))
    write(out/'eye-repair-judge.csv',output)
    print(output)


if __name__=='__main__':{'deck':deck,'judge':judge,'search':search}[sys.argv[4]](*map(Path,sys.argv[1:4]))
