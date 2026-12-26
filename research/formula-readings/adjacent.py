"""Test the supposedly unpaired writing against all the other inventory texts.
python3 -B adjacent.py RAW OOL17_PDF OUT
"""
from red import inventory,parts,all_grams,shared,write,Path,sys,clean
from itertools import groupby,accumulate
from collections import Counter,defaultdict
from bisect import bisect_right


def two(rows):
    """Two hits in order and disjoint in both documents. Rows list (source, print)."""
    c=sorted(rows)
    if not c or c[-1][0]-c[0][0]<40:return ()
    i=0
    before=None
    for a,b in c:
        while c[i][0]<=a-40:
            if before is None or c[i][1]<before[1]:before=c[i]
            i+=1
        if before and before[1]<=b-40:return *before,a,b
    return ()


def runs(c):
    by=defaultdict(list)
    for a,b in c:by[a-b].append(a)
    for diff,lst in sorted(by.items()):
        lst.sort()
        start=prev=lst[0]
        for k in lst[1:]:
            if k>prev+1:
                yield start,start-diff,prev-start+40
                start=k
            prev=k
        yield start,start-diff,prev-start+40


def connect(paths,full):
    count=Counter()
    for h,s in paths:
        allhits=shared(s,full,40)
        for k,v in sorted(allhits.items()):
            pair=two(v)
            first,second,n=max(runs(v),key=lambda r:r[-1])
            count[h[:2]]+=1
            row=dict(work=h,group=k,grams=len(v),longest=n,
                     work_at=first+1,unit_at=second+1,disjoint=int(bool(pair)),
                     positions=' '.join(str(x+1) for x in pair))
            yield row


def patterns(h,s):
    for key,pat in [('palm','يغرسالنخل'),('euphrates','قربالفرات'),
                    ('palm_near','يغرسالنخلفيقربالفرات'),('leaf','نداءالورقهعليالبحر'),
                    ('justice','فيسبيلاللهبالعدل'),('prosper','بالعدللعلكمتفلحون'),
                    ('four','شربماءالخمر')]:
        pos=s.find(pat)
        while pos>=0:
            yield dict(work=h,term=key,letter=pos+1)
            pos=s.find(pat,pos+1)


def main(raw,path,out):
    pi=[s for p,q,s in inventory(raw)]
    red=[x['body']for x in parts(path)]
    # Retain 39 letters either side of a boundary for strings crossing the gap.
    probes=[]
    for tag,body,rng in [('pi',pi,range(45)),('red',red,range(264,460))]:
        for k in rng:
            probes.append((tag,k+1,body[k],0))
            if k>0:probes.append((tag,k+1,body[k-1][-39:]+body[k],1))
    idx=all_grams([s for tag,k,s,j in probes],40)
    terms=[]
    def library():
        with (raw/'forms.tsv').open() as f:
            for h,lines in groupby(f,key=lambda v:v[:7]):
                if h[:2] not in ('BH','BB','AB'):continue
                s=clean(''.join(''.join(x.split()[2:]) for x in lines))
                terms.extend(patterns(h,s))
                if h!='BB00009':yield h,s
        for i,s in enumerate(red,1):
            terms.extend(patterns('red'+str(i),s))
        # Also compare against the rest of the corresponding book in the
        # other order. Keep adjacent sections joined in these controls.
        for h,seq in [('pi-body',pi),('red-body',red)]:
            yield h,''.join(seq)
    locations=[]
    for row in connect(library(),idx):
        tag,k,s,j=probes[row.pop('group')-1]
        if row['work']==tag+'-body':continue
        if j and (not row['disjoint'] or int(row['positions'].split()[1])>39):continue
        locations.append(dict(version=tag,unit=k,extends_left=j,**row))
    write(out/'red-cross.csv',locations)
    write(out/'red-terms.csv',terms)
    # Direct, unbroken repetitions within the colour copy.
    merged=''.join(red)
    endings=list(accumulate(map(len,red)))
    pos=defaultdict(list)
    repeats=[]
    for i in range(len(merged)-39):
        key=merged[i:i+40]
        for j in pos[key]:
            if j and merged[i-1]==merged[j-1]:continue
            n=40
            while i+n<len(merged) and merged[i+n]==merged[j+n]:n+=1
            unit=lambda j:bisect_right(endings,j)+1
            repeats.append(dict(first=unit(j),second=unit(i),
                                end_first=unit(j+n-1),end_second=unit(i+n-1),
                                first_letter=j+1,second_letter=i+1,length=n))
        pos[key].append(i)
    write(out/'red-runs.csv',sorted(repeats,key=lambda r:-r['length']))
    print('locations',len(locations),'two runs',sum(x['disjoint']for x in locations),
          'terms',len(terms),'inside',len(repeats))


if __name__=='__main__':
    assert not two([(0,80),(41,0)])
    assert two([(0,1),(40,41)])==(0,1,40,41)
    assert list(runs([(3,4),(4,5),(2,3)]))==[(2,3,42)]
    main(*map(Path,sys.argv[1:]))
