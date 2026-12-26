"""Score every paired masked judgment. No exclusion for response or recognition.
python3 -B review.py RAW OUTPUT
"""
from math import comb
from material import table,store,Path,sys,Counter,defaultdict,U,HERE
from transition import packets


def main(raw,out):
    key=[k for k,line in packets(raw)]
    rows={(j,r['key']):r for j in 'AB' for r in table(HERE/f'judgments/{j}.csv')}
    assert len(key)==len(rows)==len(set(k[2] for k in key))==232
    aligned=defaultdict(dict)
    for j,i,code,h,l,r,t,x,y,z in key:
        row=rows[j,code]
        assert int(row['batch'])==i
        assert int(row['grade']) in range(4) and int(row['recognized']) in (0,1)
        aligned[h,l,r,t][j]=row
    assert len(aligned)==116
    counts=defaultdict(Counter)
    pairs=defaultdict(Counter)
    compare=[]
    for (h,l,r,t),q in sorted(aligned.items()):
        a,b=[int(q[j]['grade']) for j in 'AB']
        flag=int(min(a,b)>=2)
        both3=int(min(a,b)==3)
        recognized=sum(int(q[j]['recognized']) for j in 'AB')
        counts[t].update(dict(n=1,A=int(a>=2),B=int(b>=2),both=flag,both3=both3,
                              single=int(min(a,b)<2<=max(a,b)),equal=int(a==b),recognized=recognized))
        pairs[h][t]+=flag
        compare.append([h,l,r,t,q['A']['key'],q['B']['key'],a,b,flag,both3,recognized])
    diffs=[d['order']-d['rival'] for d in pairs.values()]
    win=sum(x>0 for x in diffs)
    loss=sum(x<0 for x in diffs)
    n=win+loss
    summary=dict(grade_screen=counts,wins=win,ties=len(diffs)-n,losses=loss,
                 p=sum(comb(n,i) for i in range(win,n+1))/2**n if n>=10 else None,
                 sensitivity=counts['control']['both']>=12 and counts['shuffled']['both']<=1)
    out.mkdir()
    U.write(out,'key.csv','judge batch key host before after type left_word right_word sha256',key)
    U.write(out,'screen.csv','host before after type key_A key_B A B both both_3 recognition_flags',compare)
    U.write(out,'families.csv','host order rival shuffled control',[[h]+[d[t] for t in ('order','rival','shuffled','control')] for h,d in sorted(pairs.items())])
    store(out/'summary.json',summary)
    print(summary)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(p) for p in sys.argv[1:]))
