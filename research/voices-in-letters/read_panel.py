"""Locate marked cuts, then (separately) attach the key. Python 3.12 and NumPy.
python3 -B read_panel.py DATA [PRIVATE]
With no PRIVATE folder, recompute from the published calls.csv.
"""
import re,json,sys
import numpy as np
from panel import Path,Counter,defaultdict,read,write,fold,SEED

N=744
READERS=('Codex','Claude')
VER=('R','C','I')
ITEM=re.compile(r'^\s*(Q[0-9]{3})\s+(.+?)\s*$')
DRAWS=20000


def match(words,answer):
    if answer in ('0','X','?'):return answer,'','literal'
    if answer.count('|')!=1:return 'invalid','','format'
    a,b=(s.split() for s in answer.split('|'))
    if min(len(a),len(b))<1 or max(len(a),len(b))>2:return 'invalid','','length'
    needle=a+b
    for mode in ('exact','folded'):
        if mode=='folded':
            needle=list(map(fold,needle))
            words=list(map(fold,words))
            if '' in needle:break
        found=[i+len(a) for i in range(len(words)-len(needle)+1) if words[i:i+len(needle)]==needle]
        if len(found)==1:return 'cut',found[0],mode
        if found:return 'invalid','','ambiguous'
    return 'invalid','','unlocated'


def load(private):
    # No key file or boundary is accessed in this step.
    for i in range(1,5):
        rows=(private/'voice-panels'/f'panel{i}.txt').read_text().splitlines()
        assert len(rows)==N
        for reader in READERS:
            for chunk in range(1,13):
                first=(chunk-1)*62
                cards=rows[first:first+62]
                if reader=='Codex':
                    base=private/f'voice-a{i}'/f'{chunk:02d}'
                    payload=base.with_suffix('.ans').read_text()
                    task=base.with_suffix('.txt').read_text()
                else:
                    base=private/f'vread{i}{chunk:02d}'
                    response=json.loads((base/'review.json').read_text())
                    assert not response.get('is_error')
                    payload=response['result']
                    task=(base/'task.txt').read_text()
                assert [s for s in task.splitlines() if ITEM.match(s)]==cards,(reader,i,chunk)
                answers=defaultdict(list)
                for line in payload.splitlines():
                    if a:=ITEM.match(line):
                        answers[a[1]].append(a[2])
                assert set(answers)<={s.split()[0] for s in cards},(reader,i,chunk)
                for j,line in enumerate(cards,first+1):
                    name,*text=line.split()
                    assert name==f'Q{j:03d}'
                    options=answers.get(name,())
                    if len(options)==1:
                        call,place,mode=match(text,options[0])
                    elif options:
                        call,place,mode='invalid','','duplicate'
                    else:
                        call,place,mode='missing','','missing'
                    yield dict(reader=reader,panel=i,chunk=chunk,item=name,n=len(text),
                               call=call,place=place,format=mode)


def attach(folder):
    subjects={r['key']:r for r in read(folder/'joins.csv')
              if r['status']=='usable' and r['id'].startswith('BH')}
    variants={(r['panel'],r['item']):r for r in read(folder/'key.csv')}
    assert len(variants)==4*N and len(subjects)==N
    marks=defaultdict(lambda:defaultdict(list))
    seen=set()
    calls=read(folder/'calls.csv')
    stats=Counter()
    for answer in calls:
        reader=answer['reader']
        p,id=answer['panel'],answer['item']
        assert reader in READERS and (reader,p,id) not in seen
        seen.add((reader,p,id))
        item=variants[p,id]
        assert item['n']==answer['n']
        key,version=item['key'],item['version']
        row=subjects[key]
        pos=int(answer['place'] or 0)
        call=answer['call']
        if call=='cut':assert 1<=pos<int(answer['n'])
        else:assert pos==0 and call in ['0','X','?','missing','invalid']
        outcome=call
        if pos:outcome='hit' if abs(pos-int(row['first']))<=1 else 'away'
        marks[reader,key][version].append(outcome)
        stats[reader,row['voice'],version,outcome]+=1
    assert len(calls)==8*N
    tally=[]
    for reader in READERS:
        for voice in ['quoted','letter']:
            for v in VER:
                count={k:stats[reader,voice,v,k] for k in ['hit','away','0','?','X','missing','invalid']}
                tally.append(dict(reader=reader,voice=voice,version=v,n=sum(count.values()),
                                  **dict(zip('hit away unbroken unsure recognized missing invalid'.split(),
                                             count.values()))))
    return subjects,marks,tally


def compare(votes,both_intact=False):
    if any('X' in votes[k] for k in VER):return None
    assert [len(votes[k]) for k in VER]==[1,1,2]
    sample=[[int(v=='hit') for v in votes[k] if v in {'0','hit','away'}] for k in VER]
    if not all(sample) or (both_intact and len(sample[-1])<2):return None
    return tuple(sum(a)/len(a) for a in sample)


def rate(subset):
    if not subset:return {}
    ids=sorted(set(f for f,v in subset))
    lookup={f:j for j,f in enumerate(ids)}
    data=np.zeros((len(ids),4),float)
    for f,v in subset:data[lookup[f]]+=(*v,1.)
    rng=np.random.default_rng(SEED)
    chosen=rng.integers(0,len(ids),size=(DRAWS,len(ids)))
    sums=data.sum(axis=0)
    draws=data[chosen].sum(axis=1)
    r,c,i=sums[:3]/sums[3]
    R,C,I=(draws[:,:3]/draws[:,3:4]).T
    ok=C>I
    def interval(k,values):
        a,b=np.percentile(values,[2.5,97.5]) if len(values) else ('','')
        return {k+'_low':a,k+'_high':b}
    ratio=(c-r)/(c-i) if c>i else ''
    band=interval('fraction',(C[ok]-R[ok])/(C[ok]-I[ok]))
    res=dict(families=len(ids),readings=len(subset),R=r,C=c,I=i,benefit=c-r,
        **interval('benefit',C-R),contrast=c-i,**interval('contrast',C-I),
        fraction=ratio,**band,nonpositive=int((~ok).sum()),
        sensitive=int(c-i>=.4),fraction_pass=int(c-i>=.4 and ratio>=.5 and
                         band['fraction_low']>0 and int((~ok).sum())<.025*DRAWS))
    return {k:round(float(v),6) if isinstance(v,(float,np.floating)) else v for k,v in res.items()}


def membership(subjects,marks):
    result=[]
    sequences=[]
    pairs=[]
    for voice in ('quoted','letter'):
        rows={k:s for k,s in subjects.items() if s['voice']==voice}
        for scope in ('both','Codex','Claude','complete'):
            votes=[]
            cases=set()
            for k,s in rows.items():
                available={r:compare(marks[r,k],scope=='complete') for r in READERS}
                if scope=='complete' and None in available.values():continue
                for reader,v in available.items():
                    if (reader==scope or scope in ('both','complete')) and v is not None:
                        votes.append((s['family'],v))
                        cases.add(k)
            result.append(dict(voice=voice,readers=scope,joins=len(cases),**rate(votes)))
        lookup={(s['id'],int(s['join'])):k for k,s in rows.items()}
        for k,s in rows.items():
            nxt=lookup.get((s['id'],int(s['join'])+1))
            assert bool(nxt)==bool(int(s['next']))
            if not nxt:continue
            usable=all(compare(marks[r,z]) is not None for r in READERS for z in (k,nxt))
            good={v:int(usable and all(marks[r,z][v]==['0'] for r in READERS for z in (k,nxt)))
                  for v in ['R','C']}
            pairs.append(dict(voice=voice,work=s['id'],family=s['family'],first=k,second=nxt,
                              usable=int(usable),**good))
        for v in ['R','C','both','R_only','C_only','eligible']:
            def ok(r):
                if r['voice']!=voice or not r['usable']:return False
                if v=='eligible':return True
                if v=='both':return r['R'] and r['C']
                if v.endswith('_only'):return r[v[0]] and r['R']!=r['C']
                return r[v]
            items=[r for r in pairs if ok(r)]
            sequences.append(dict(voice=voice,version=v,stretches=len(items),
                    works=len(set(r['work'] for r in items)),families=len(set(r['family'] for r in items))))
    return result,sequences,pairs


def fixture():
    s='و إنّ اللّه يحبّ الصابرين'.split()
    assert match(s,'إنّ اللّه | يحبّ الصابرين')==('cut',3,'exact')
    assert match(s,'الله | يحب')==('cut',3,'folded')
    assert match(s+s,'الله | يحب')[-1]=='ambiguous'
    assert match(s,'0')[0]=='0' and match(s,'?')[0]=='?'
    v=dict(R=['away'],C=['hit'],I=['0','?'])
    assert compare(v)==(0,1,0) and compare(v,True) is None
    assert compare({**v,'I':['0','X']}) is None
    assert compare({**v,'I':['0','hit']})==(0,1,.5)
    assert rate([('A',(0,1,0)),('A',(0,1,0)),('B',(0,1,0))])['fraction_pass']
    assert not rate([('A',(0,0,0))])['fraction_pass']


def main(folder,private=None):
    fixture()
    if private:
        answers=list(load(private))
        print(Counter((r['reader'],r['format']) for r in answers))
        write(folder/'calls.csv',' '.join(answers[0]),answers)
    subjects,marks,tally=attach(folder)
    result,seq,pairs=membership(subjects,marks)
    for label,rows in [('tally',tally),('comparison',result),('successive',seq),('stretches',pairs)]:
        write(folder/(label+'.csv'),' '.join(rows[0]),rows)
    for r in result:
        if r['readers']=='both':print(r)
    for r in seq:print(*r.values())


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
