"""Evaluate the 38 words immediately after each previously located prompt.
python3 -B speech_read.py RAW PREP OUT
"""
from speech import read,write,docs,Path,sys,groupby,norm,defaultdict,CALLS,APA
from cue_rivals import prefix,reference
from itertools import accumulate
from bisect import bisect_right
from fractions import Fraction
import re


def answers(raw,ids):
    needed={v.split('-')[0]for v in ids}
    bank={}
    for h,lines in groupby((s for s in(raw/'forms.tsv').open()if s[:7]in needed),lambda s:s[:7]):
        w=[];index=[]
        for s in lines:
            _,p,*x=s.split()
            for k,v in enumerate(x,1):
                v=norm(v)
                if v:w.append(v);index.append(f'{h}-{p}-{k}')
        for i,q in enumerate(index):
            if q in ids:
                assert w[i]in CALLS and w[i+1]in APA
                z=w[i+1:i+39]
                assert len(z)==38 and q not in bank
                bank[q]=(''.join(z[:19]),''.join(z[19:]),''.join(z[::-1]))
    assert set(bank)==ids
    return bank


def compare(doc,cut,name,answers,check):
    def fit(key,at):
        span=doc[at:at+len(key)*6//5+12]
        d,b=prefix(key,span)
        if check:assert (d,b)==reference(key,span)
        return Fraction(len(key)-d,len(key)),b
    l,r,back=answers[name]
    x,i=fit(l,cut)
    y,j=fit(r,cut+i)
    z,k=fit(l+r,cut)
    u,_=fit(back,cut)
    trials=[(fit(a+b,cut)[0],q) for q,(a,b,_) in answers.items()if q!=name]
    best,alt=max(trials)
    rank=1+sum(t>=z for t,q in trials)
    good=int(min(x,y,z)>=Fraction(4,5)and z>u and rank==1)
    score=lambda q:round(float(q),7)
    return dict(n1=len(l),n2=len(r),s1=score(x),s2=score(y),both=score(z),reverse=score(u),
                best_alt=alt,alt_score=score(best),through=rank,success=good,
                start=cut,split=cut+i,finish=cut+i+j,whole_end=cut+k)


def summarize(rows):
    result=[]
    for move in (0,1):
        for group in ('all','single','paired','extra'):
            selected=[r for r in rows if r['shift']==move and
                   (group=='all'or r['use']==group)]
            if not selected:continue
            by=defaultdict(list)
            for r in selected:by[r['id']].append(r)
            if group=='paired':assert all(len(g)==2 for g in by.values())
            result.append(dict(scope=group,shift=move,places=len(selected),families=len(by),
                success=sum(r['success'] for r in selected),
                family_all=sum(all(r['success']for r in g)for g in by.values()),
                first=sum(r['s1']>=.8 for r in selected),second=sum(r['s2']>=.8 for r in selected),
                full=sum(r['both']>=.8 for r in selected),rank=sum(r['through']==1 for r in selected)))
    return result


def run(raw,prep,out):
    lock={r['id']:r for r in read(out/'speech-lock.csv')}
    assert len(lock)==len({r['family']for r in lock.values()})==690
    bank=answers(raw,set(lock))
    hits=defaultdict(list)
    for r in read(out/'speech-lookup.csv'):
        if int(r['hit']):hits[int(r['volume'])].append(r)
    meta={r['PIN']:r['Manuscripts']for r in read(raw/'catalog.csv')}
    rows=[]
    for v,data in docs(prep,hits):
        body=''.join(s for p,i,s in data)
        ends=list(accumulate(len(s)for p,i,s in data))
        for m in hits[v]:
            name=m['pin'];entry=lock[name]
            listed=int(bool(re.search(f'INBA0*{v}:',meta[name[:7]])))
            assert str(v)in entry['editions'].split()
            use=('single'if entry['hits']=='1' else 'paired'if str(v)in (entry['source'],entry['dest'])else 'extra')
            for shift in (0,1):
                a=int(m['end'])+shift*len(bank[name][0])
                z=compare(body,a,name,bank,False)
                if len(rows)<2:
                    l,r,_=bank[name]
                    assert reference(l+r,body[a:a+len(l+r)*6//5+12])==prefix(l+r,body[a:a+len(l+r)*6//5+12])
                stop=bisect_right(ends,max(z['finish'],z['whole_end'])-1)
                endp,endj=data[stop][:2]if stop<len(data)else ('','')
                rows.append(dict(id=name,work=name[:7],family=entry['family'],lang=entry['lang'],
                       volume=v,use=use,listed=listed,page=m['last'],paragraph=m['end_para'],
                       end_page=endp,end_paragraph=endj,shift=shift,**z))
    assert len(rows)==408
    write(out/'speech-readings.csv',rows)
    report=summarize(rows)
    write(out/'speech-results.csv',report)
    for line in report:print(line)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
