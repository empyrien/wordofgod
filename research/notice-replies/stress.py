"""Follow-up documentary checks. Never include these attempted rescues in the main score.
python3 -B stress.py DOCS MORE RAW BASE NEW OUT
"""
import csv,json,re,html,sys
from collections import defaultdict
from pathlib import Path
from itertools import accumulate
from bisect import bisect_right
from hashlib import sha256
from each import HERE,U,extra,scan,read,collect,index16
from packet import index,locate,collapse
from current import files,inv


def relaxed(s,idx,items):
    guesses=defaultdict(set)
    for i in range(len(s)-15):
        for key,arm,pos in idx.get(s[i:i+16],()):
            guesses[key,arm].add(i-pos)
    found=defaultdict(set)
    for (key,arm),starts in guesses.items():
        q=items[key][1+arm]
        for start in starts:
            a=max(0,start-25)
            b=min(len(s),start+125)
            if b-a<75:continue
            d,n=U.least(q,s[a:b])
            if d>25:continue
            j=a+n
            d2,w=U.least(q[::-1],s[a:j][::-1])
            assert d2==d
            if any(q[i:i+16] in s[j-w:j] for i in range(85)):
                found[key,arm].add((j-w,j,d))
    for key in sorted({k for k,arm in found}):
        for a,b,d in sorted(found[key,0]):
            for c,e,f in sorted(found[key,1]):
                if 0<=c-b<=20000:
                    yield key,a,b,c,e,d,f,c-b-items[key][3]


def passages(source):
    # Full addresses. Exclude the closing quotation marker and reporting text.
    for h,x,y in [('BH00139',33,39),('BH00139',41,43),('BH00139',45,46),
                  ('BH00107',28,30),('BH00107',32,34)]:
        q=sum((source[h][j] for j in range(x,y+1)),[])
        if (h,y) in (('BH00139',46),('BH00107',34)):
            cut=q.index('انتهي')
            assert cut>=len(q)-3
            q=q[:cut]
        yield h,x,y,len(q),''.join(q)


def editions(docs,base,new,source,passages):
    checks=[]
    hashes=json.loads((HERE.parent/'long-additions/current/hashes.json').read_text())
    for suffix,p in [('2','BH00139'),('c','BH00180'),('d','BH00107')]:
        tar='original-'+suffix+'.tar'
        assert sha256((new/tar).read_bytes()).hexdigest()==hashes[tar]
        ab=[next(b for f,b in files(folder,tar,flag) if f==p+'.txt') for folder,flag in [(base,False),(new,True)]]
        counts=[len(inv.paragraphs(b)) for b in ab]
        checks.append([p,*counts,int(ab[0]==ab[1]),*[sha256(b).hexdigest() for b in ab]])
    path=docs/'additional-tablets-bahaullah.xhtml'
    assert sha256(path.read_bytes()).hexdigest()=='238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7'
    txt=path.read_text()
    ps={k:U.letters(html.unescape(re.sub(r'<[^>]*>','',s))) for k,s in
        re.findall(r'<a class="sf" id="([0-9]+)"></a>(.*?)</p>',txt,re.S)}
    allwords=U.letters(html.unescape(re.sub(r'<[^>]*>',' ',txt)))
    details=[]
    for x,y,opening,body in [(17,18,'480894028','480894029'),(20,21,'172357861','172357862'),(23,24,'172357864','172357865')]:
        h=source['BH00180']
        s=''.join(h[x]+h[y])
        if s.endswith('انتهي'):s=s[:-5]
        z=ps[opening]+ps[body].split('انتهي')[0]
        # Local distance in both directions also distinguishes an extra leading or trailing string.
        details.append(['BH00180',x,y,opening,body,len(s),len(z),U.least(s,z)[0],U.least(z,s)[0]])
    for h,x,y,w,q in passages:
        matches=collapse(locate([q],index([q]),allwords))
        details.append([h,x,y,'','',len(q),len(allwords),min((m[-1] for m in matches),default='outside'),''])
    return checks,details


def run(docs,more,raw,base,new,out):
    allitems,table=collect(docs,more)
    missing={r['key'] for r in csv.DictReader((HERE/'ordered/outcomes.csv').open()) if not r['linked']}
    assert len(missing)==11
    items={k:v for k,v in allitems.items() if k in missing}
    idx=index16(items)
    terms={k:U.letters(v[0]) for k,v in items.items()}
    # A run longer than or equal to 8 contains an 8-letter seed. All observed maxima exceed this.
    ix=defaultdict(list)
    for k,t in terms.items():
        for i in range(len(t)-7):
            ix[t[i:i+8]].append((k,i))
    source=defaultdict(dict)
    for line in (raw/'forms.tsv').open():
        if line.partition('\t')[0] in ('BH00139','BH00107','BH00180'):
            p,n,*w=line.split()
            source[p][int(n)]=[U.letters(t) for t in w]
    units=list(passages(source))
    queries=[u[-1] for u in units]
    qindex=index(queries)
    checks,document=editions(docs,base,new,source,units)
    parallels=[]
    def compare(name,text,where=None):
        for j,a,b,d in collapse(locate(queries,qindex,text)):
            h,x,y,w,q=units[j]
            if h!=name:
                first,last=where(a,b) if where else ('','')
                parallels.append([h,x,y,w,len(q),name,a,b,d,first,last])
    best={k:0 for k in terms}
    maxima=defaultdict(set)
    wide=[]
    for p,w in read(raw):
        s=''.join(w)
        compare(p,s)
        if not re.fullmatch('BH[0-9]+',p):continue
        for r in relaxed(s,idx,items):wide.append([r[0],p,*r[1:]])
        for j in range(len(s)-7):
            for k,i in ix.get(s[j:j+8],()):
                t=terms[k]
                if j and i and s[j-1]==t[i-1]:continue
                n=8
                while i+n<len(t) and j+n<len(s) and t[i+n]==s[j+n]:n+=1
                if n>best[k]:
                    best[k]=n
                    maxima[k].clear()
                if n==best[k]:maxima[k].add((p,i,j))
    assert min(best.values())>=8
    longest=[[k,p,best[k],i,j,int(best[k]>=50)]
             for k in sorted(maxima) for p,i,j in sorted(maxima[k])]
    count=0
    for lib in [scan.sources(docs),extra(more)]:
        for vol,words in lib:
            count+=1
            offsets=list(accumulate(len(t) for t,p,n in words))
            def pages(a,b):
                return [words[bisect_right(offsets,x)][1] for x in (a,b-1)]
            compare(str(vol),''.join(t for t,p,n in words),pages)
    assert count==49
    out.mkdir()
    U.write(out,'wider.csv','key host a b c e edits_L edits_R excess',wide)
    U.write(out,'exact.csv','key host longest in_notice in_host usable',longest)
    U.write(out,'parallels.csv','host first last tokens letters source start stop edits page_start page_end',parallels)
    U.write(out,'digital.csv','host old_paragraphs new_paragraphs equal old_sha256 new_sha256',checks)
    U.write(out,'official.csv','host first last invocation body letters comparison_size cost_in_comparison reverse_cost',document)
    U.write(out,'units.csv','host first last tokens letters',[list(u[:-1])+[len(u[-1])] for u in units])
    print('Located with wider tolerance',len({r[0] for r in wide}),'Exact runs',len(longest),
          'Parallels',len(parallels))


if __name__=='__main__':
    if not __debug__:raise ValueError('Use assertions')
    run(*(Path(p) for p in sys.argv[1:]))
