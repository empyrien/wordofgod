"""Cross-check both language sections, including a seed-free search of the three plural bodies.
python3 -B parts.py PRIVATE_SCAN_DIR PREPARED_INVENTORY OUTPUT
"""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
import string
import sys

from gather_sites import read, write, letters
from hidden import hits
from novelty import read as encoded, edit_substring

PLURAL = (66, 68, 69)


def queries(raw):
    # Same single-byte encoding as prepare.py.
    chars = ''.join(map(chr,range(ord('ء'),ord('غ')+1))) + ''.join(
        map(chr,range(ord('ف'),ord('ي')+1))) + 'پچژگ'
    enc = dict(zip(chars,string.ascii_letters+string.digits))
    def pack(w):
        return ''.join(enc[x] for x in letters(''.join(w)))
    arabic, persian = {}, {}
    for line in (raw/'forms.tsv').open():
        if line.startswith(('BH00386\t','BH00113\t')):
            h,n,*w=line.split()
            n=int(n)
            if h=='BH00386' and n>=3:
                no=n-2
                # The three long vocatives have more than three tokens.
                skip={19:4,66:5,70:8}.get(no,3)
                arabic[no]=pack(w[skip:])
            elif h=='BH00113' and 2<=n<=86:
                persian[n-1]=pack(w)
    assert sorted(arabic)==list(range(1,72))
    assert sorted(persian)==list(range(1,86))
    return arabic,persian


def exhaustive(pattern, text):
    """Distance and first exclusive end attaining it. Free prefix and suffix."""
    bits=defaultdict(int)
    m=len(pattern)
    for i,char in enumerate(pattern):
        bits[char] |= 1<<i
    high=1<<(m-1)
    mask=(1<<m)-1
    p,n=mask,0
    best=score=m
    end=0
    for j,char in enumerate(text,1):
        eq=bits[char]
        xv=eq | n
        xh=(((eq & p)+p)^p) | eq
        ph=n | ~(xh | p)
        mh=p & xh
        score+=bool(ph & high)-bool(mh & high)
        ph <<= 1
        mh <<= 1
        p=(mh | ~(xv | ph)) & mask
        n=ph & xv
        if score<best:
            best,end=score,j
            if not score:break
    return best,end


def verify():
    # Compare both cost and earliest ending to an independent full recurrence.
    from itertools import product
    cases=[''.join(t) for n in range(1,6) for t in product('ab',repeat=n)]
    for q in cases:
        for s in cases+['']:
            d=[0]*(len(s)+1)
            for a in q:
                new=[d[0]+1]
                for j,b in enumerate(s,1):
                    new.append(min(d[j]+1,new[-1]+1,d[j-1]+(a!=b)))
                d=new
            assert exhaustive(q,s)==(min(d),d.index(min(d)))


def tables(folder,raw,out):
    out.mkdir(parents=True,exist_ok=True)
    ar,pe=queries(raw)
    vpages=defaultdict(list)
    for r in read(folder/'prep/coordinates.tsv'):
        vpages[r['witness']].append((int(r['word_offset']),int(r['page']),int(r['paragraph'])))
    def at(v,w):
        a=vpages[v]
        return a[bisect_right(a,(w,10**10,10**10))-1][1] if a else ''
    # All competing clusters count. As in hidden.py the top match must be
    # more than double the runner up, with at least five seed positions.
    counts,places,others=[],[],[]
    for file,kind in [('witnesses','copy'),('records','record')]:
        for v,fam,s,ix in encoded(folder/'prep'/(file+'.tsv')):
            for lang,qs in [('P',pe),('A',ar)]:
                if kind=='record' and lang=='P':continue
                # Preserve queries which match away from the main run as well.
                groups=defaultdict(list)
                for t in hits(qs,s):
                    groups[t['item']].append(t)
                leaders=[]
                for item,group in sorted(groups.items()):
                    group.sort(key=lambda r:-r['match'])
                    best=group[0]['match']
                    runner=group[1]['match'] if len(group)>1 else 0
                    for j,t in enumerate(group):
                        k=max(0,bisect_right(ix,t['start'])-1)
                        secure=j==0 and best>=5 and best>2*runner and t['width']>=18
                        if secure:
                            leaders.append((t['start'],item,k))
                        if kind=='copy' and (v in ('30','36') or t['match']>=5 or item in PLURAL and lang=='A'):
                            places.append(dict(source=v,language=lang,**t,rank=j+1,clusters=len(group),
                                               secure=int(secure),word=k,page=at(v,k)))
                        if lang=='A' and v!='BH00386' and t['match']>=5:
                            m=len(qs[item])
                            a=max(0,t['low']-m//2)
                            b=min(len(s),t['high']+m+m//2)
                            d=edit_substring(qs[item],s[a:b])
                            others.append(dict(kind=kind,source=v,item=item,word=k,page=at(v,k),
                                               width=t['width'],hits=t['match'],letters=m,
                                               distance=d,within_fifth=int(5*d<=m)))
                if kind=='copy':
                    ordered=sorted(leaders)
                    counts.append(dict(source=v,language=lang,secure=len(ordered),
                                       order=' '.join(str(i) for _,i,w in ordered)))
    for name,rows in [('passages',counts),('locations',places),('arabic-body',others)]:
        write(out/(name+'.csv'),' '.join(rows[0]),rows)
    print('Secure leaders per volume, threshold for display 15')
    for r in counts:
        if r['secure']>=15:
            print(r['source'],r['language'],r['secure'],r['order'],flush=True)


def plural(folder,raw,out):
    verify()
    ar,pe=queries(raw)
    out.mkdir(parents=True,exist_ok=True)
    matches=[]
    for file,kind in [('witnesses','copy'),('records','record')]:
        by=defaultdict(list)
        for v,fam,s,ix in encoded(folder/'prep'/(file+'.tsv')):
            for item in PLURAL:
                q=ar[item]
                d,end=exhaustive(q,s)
                # A start range, not an inferred exact beginning.
                lo=max(0,end-len(q)-d)
                hi=max(0,end-len(q)+d)
                assert edit_substring(q,s[lo:end])==d
                by[item].append(dict(item=item,kind=kind,source=v,letters=len(q),edits=d,
                            first_possible=max(0,bisect_right(ix,lo)-1),
                            last_possible=max(0,bisect_right(ix,hi)-1),
                            word_end=bisect_left(ix,end),letter_end=end,within_fifth=int(5*d<=len(q))))
        for item,rows in by.items():
            ordered=sorted(rows,key=lambda r:r['edits'])
            for i,r in enumerate(ordered):
                if kind=='copy' or i<10 or r['within_fifth'] or r['source']=='BH00113':
                    matches.append(dict(**r,searched=len(rows)))
            print('tested',kind,len(rows),item,[(r['source'],r['edits']) for r in ordered[:5]],flush=True)
    write(out/'plural.csv',' '.join(matches[0]),matches)


if __name__=='__main__':
    which=sys.argv[4] if len(sys.argv)>4 else 'both'
    assert which in ('tables','plural','both')
    args=tuple(map(Path,sys.argv[1:4]))
    if which!='plural':tables(*args)
    if which!='tables':plural(*args)
