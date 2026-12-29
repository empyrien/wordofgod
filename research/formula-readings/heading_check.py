"""Check the full alignments of the registered matches and the copies of each.
python3 -B heading_check.py RAW PREP PAGE_SEEK OUT
"""
from heading_read import read,write,sys,Path,texts,trimmed,letters,defaultdict,Counter
from heading_lock import paras,num,re,reference
from page_words import get,checks
from bisect import bisect_right


def stream(path):
    pieces=[];loc=[];p=0;off=0
    for k,t in enumerate(paras(path)):
        s=num(t)
        z=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',s)
        if z:p=int(z[1]or z[2]);s=s[z.end():]
        q=''.join(letters(w)for w in s.split())
        if q:
            pieces.append(q);off+=len(q);loc.append((off,p,k))
    return ''.join(pieces),loc


def run(raw,prep,prog,out):
    checks(prog)
    lock=[r for r in read(out/'heading-lookup.csv') if r['reason']=='eligible']
    main={r['id']:r for r in read(out/'heading-read.csv') if r['arm']=='main'}
    byvol=defaultdict(list)
    for r in lock:byvol[r['volume']].append(r)
    words=texts(raw,lock);results=[]
    for m in read(prep/'witness-manifest.tsv','\t'):
        v=m['witness']
        if v not in byvol:continue
        full,loc=stream(Path(m['docx']))
        ends=[t[0]for t in loc]
        for r in byvol[v]:
            q=''.join(trimmed(words,r));i=int(r['offset'])
            assert reference(q[:94],full[i:i+94])==int(r['cost'])
            assert loc[bisect_right(ends,i)][2]==int(r['paragraph'])
            start=max(0,i-94);end=min(len(full),i+2*len(q)+500)
            d,a,b=get(prog,full[start:end],[q])[0]
            a+=start;b+=start
            j,k=bisect_right(ends,a),bisect_right(ends,b-1)
            results.append(dict(id=r['id'],main=int(r['id']in main),volume=v,page=r['page'],
                header=int(r['header']),family=r['family'],pin=r['pin'],n=len(q),
                edit=d,ratio=round(1-d/len(q),6),pass80=int(5*d<=len(q)),offset=i,
                delta=a-i,begin=a,end=b,first=loc[j][1],last=loc[k][1],para=loc[j][2],end_para=loc[k][2]))
    assert len(results)==len(lock)
    for z in [results,[r for r in results if r['main']]]:
        print(len(z),Counter((r['header'],r['pass80'],abs(r['delta'])<=9) for r in z))
    write(out/'heading-check.csv',results)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
