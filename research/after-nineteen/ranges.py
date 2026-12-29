"""Intersect independently chosen ranges in every masked packet, then count families.
python3 -B ranges.py RAW OUTPUT [PRIVATE_REVIEW]
"""
from collections import Counter,defaultdict
from pathlib import Path
import sys,json
from sweep import read,packets,HERE
from stream import write,sign


def intersect(a,b):
    if a[0]<2 or b[0]<2:return 0,0,0
    lo,hi=max(a[1],b[1]),min(a[2],b[2])
    if hi<lo:return 0,0,0
    return lo,hi,hi-lo+1


def main(raw,out,review=None):
    votes={}
    for judge in 'AB':
        for r in read(HERE/f'sweep/judgments/{judge}.csv'):
            assert r['key'] not in votes
            votes[r['key']]=r
    pairs=defaultdict(dict)
    texts={}
    keys=[]
    for row,line in packets(raw):
        keys.append(row)
        j,n,k,h,label,kind,start,count,indices,digest=row
        r=votes[k]
        assert int(r['batch'])==n
        g,a,b=map(int,[r['grade'],r['first'],r['last']])
        assert 0<=g<=3
        if g<2:assert a==b==0
        else:assert 1<=a<=b-5<=count-5,(j,n,k,g,a,b,count)
        group=h,label,kind,start
        assert j not in pairs[group]
        pairs[group][j]=g,a,b,k
        data=(line.split()[1:],indices)
        assert texts.setdefault(group,data)==data
    assert len(keys)==len(votes)==len(set(r[2] for r in keys))==1202 and len(pairs)==601
    screen=[]
    lines=[]
    summary=defaultdict(Counter)
    groups=defaultdict(lambda:defaultdict(int))
    for group,pair in sorted(pairs.items()):
        h,label,kind,start=group
        x,y=pair['A'],pair['B']
        lo,hi,length=intersect(x,y)
        plant=max(0,min(hi,18)-max(lo,7)+1) if kind=='planted' else 0
        inspect=length>=6 or any(g==3 and b-a+1>=8 for g,a,b,k in (x,y))
        words,indices=texts[group]
        if inspect:
            lines.append(f'{h} {kind} {start} {lo}-{hi}\n'+' '.join(words)+'\n'+indices+'\n'+
                         '\n'.join(f'{k} {g} {a}-{b} '+votes[k]['comment'] for g,a,b,k in (x,y))+'\n')
        screen.append([h,label,kind,start,len(words),*x,*y,lo,hi,length,plant,int(inspect)])
        summary[kind].update(n=1,A=int(x[0]>=2),B=int(y[0]>=2),read=int(inspect),six=int(length>=6),
                             eight=int(length>=8),twelve=int(length>=12),inside=int(plant>=6))
        if kind in ('actual','shuffle','alternative') and label:
            groups[h][kind]=max(groups[h][kind],length)
    assert len(groups)==140 and all(len(g)==3 for g in groups.values())
    ok=summary['intact']['six']>=12 and summary['scrambled']['six']<=2 and summary['planted']['inside']>=5
    comparisons={}
    for who in ('BB','BH'):
        for alt in ('alternative','shuffle'):
            ds=[int(g['actual']>=6)-int(g[alt]>=6) for h,g in groups.items() if h.startswith(who)]
            stats=sign(ds)
            stats.update(n=len(ds),meets_gate=ok and stats['p'] is not None and stats['p']<=0.01/4)
            comparisons[who+'_'+alt]=stats
    out.mkdir(exist_ok=True)
    write(out,'key','judge batch key work primary kind start count one_based_words sha256',keys)
    write(out,'screen','work primary kind start count gradeA firstA lastA keyA gradeB firstB lastB keyB lo hi length inside inspect',screen)
    write(out,'families','work actual alternative shuffle',[[h,g['actual'],g['alternative'],g['shuffle']] for h,g in sorted(groups.items())])
    stats=dict(calibrated=ok,blocks=summary,family_sign_test=comparisons)
    (out/'summary.json').write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n')
    print(json.dumps(stats,sort_keys=True))
    if review:review.write_text('\n'.join(lines),encoding='utf8')


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*map(Path,sys.argv[1:]))
