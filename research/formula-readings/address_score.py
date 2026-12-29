"""Read following text only after freezing the complete eight-word predictions.
python3 -B address_score.py RAW OUT
"""
from address_lock import Path,sys,read,write,Counter,digest,norm,enumerate_sites
from math import comb


def judge(want,alt,truth,j):
    same=[i for i in range(8)if want[i]==alt[i]]
    state=lambda i:'win'if truth[i:i+1]==[want[i]]else 'loss'if truth[i:i+1]==[alt[i]]else 'miss'
    return dict(decision=state(j),terminal=int(j>=len(truth)),right=truth[j]if j<len(truth)else '',
                available=len(truth),all8=int(truth==want),alt8=int(truth==alt),
                right8=sum(x==y for x,y in zip(want,truth)),opportunities=len(same),
                preserved=sum(truth[i:i+1]==[want[i]]for i in same),
                before=sum(i<j and truth[i:i+1]==[want[i]]for i in same),
                after=sum(i>j and truth[i:i+1]==[want[i]]for i in same),
                just_before=int(j>0 and truth[j-1:j]==want[j-1:j]),
                just_after=int(j<7 and truth[j+1:j+2]==want[j+1:j+2]))


def totals(arm,rows):
    for variant in ('adapt','keep'):
        for case in ('main','unique','forty','all'):
            z=[r for r in rows if r['kind']==variant and
               (r[case]if case in ('main','unique')else r['common']==40 if case=='forty'else True)]
            c=Counter(r['decision']for r in z);wins=c['win'];n=wins+c['loss']
            p=sum(comb(n,k)for k in range(wins,n+1))/2**n
            yield dict(arm=arm,kind=variant,case=case,n=len(z),targets=len({r['family']for r in z}),
                donors=len({r['donor_family']for r in z}),anchors=len({r['anchor']for r in z}),
                win=wins,loss=n-wins,miss=c['miss'],p=p,passed=int(n>=20 and p<=.005),
                **{k:sum(r[k]for r in z)for k in ['terminal','all8','alt8','right8','opportunities',
                                                 'preserved','before','after','just_before','just_after']})


def run(raw,out):
    t=list('abcdefgh');u=list('abcDefgh')
    assert judge(t,u,t,3)['decision']=='win'and judge(t,u,u,3)['decision']=='loss'
    assert judge(t,u,t[1:],3)['decision']=='miss'and judge(t,u,[],3)['terminal']==1
    family={r['pin']:r['family']for r in read(raw/'records.csv')}
    rows=[];result=[]
    for arm in ('pilot','second'):
        frozen=read(out/f'address-{arm}-lock.csv')
        ans=list(enumerate_sites(raw,arm))
        assert [{k:str(v)for k,v in r.items()}for r,*_ in ans]==frozen
        needed={r['pin']for r in frozen};words={}
        for line in (raw/'forms.tsv').open():
            if line[:7]not in needed:continue
            h,p,*w=line.split()
            words[h,int(p)]=[v for y in w if(v:=norm(y))]
        panel=[]
        for r,base,good,alt in ans:
            assert (r['pred8'],r['other8'])==(digest(good),digest(alt))
            i=r['word']-1
            truth=words[r['pin'],r['paragraph']][i:i+8]
            info=judge(good,alt,truth,r['focus']-1)
            panel.append({**r,'donor_family':family[r['donor']],**info})
        result.extend(totals(arm,panel));rows+=panel
    write(out/'address-score.csv',rows)
    write(out/'address-summary.csv',result)
    for r in result:
        if r['case']=='main':print(r)


if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
