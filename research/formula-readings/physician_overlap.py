"""Look for a single text or two extracts. Rebuild as in physician.md.
python3 -B physician_overlap.py COLLECTION BRL_HTML OUT
"""
import sys,re,html
from xml.etree import ElementTree as ET
from pathlib import Path
from hashlib import sha256
from collections import defaultdict,Counter
from physician import inv,save,digits

DOC='BH00219'
OTHER='BH00200'
BRL='BRL547'
SOURCE='https://www.bahai.org/fa/library/authoritative-texts/bahaullah/additional-tablets-bahaullah/129409934/1'
K=12

def official(path):
    # Read only the paragraphs of this document. Preserve the reference numbers.
    raw=path.read_bytes()
    if path.suffix=='.xhtml':
        assert sha256(raw).hexdigest()=='238d6921bfea1b8dcb44626b4908c01a976bc715fb76b197002f0410e08fb9d7'
        sections=[d for d in ET.fromstring(raw).iter() if d.get('class')=='xc dd']
        d=next(d for d in sections if any(i.get('id')=='411429384' for i in d.iter()))
        pairs=[(p.find('.//{*}a').get('id'),''.join(p.itertext())) for p in d[0].iter() if p.tag.endswith('}p')]
        assert len(pairs)==27 and pairs[-1][0]=='598811489'
        return pairs
    doc=raw.decode('utf-8')
    pairs=[(p[1],html.unescape(re.sub(r'<[^>]*>','',q)))
           for q in re.findall(r'<p\b[^>]*>.*?</p>',doc,re.S)
           if (p:=re.search(r'class="brl-location" id="([0-9]+)"',q))]
    assert len(pairs)==27 and pairs[0][0]=='413897757' and pairs[-1][0]=='598811489'
    # Heading includes a footnote callout immediately after the digits.
    assert digits(pairs[-1][1]).strip().endswith('1298')
    return pairs

def lines(raw):
    return [(str(i),s)for i,s in enumerate(inv.paragraphs(raw),1)]

def stream(pars,compact=False):
    tokens=[];ptr=[]
    for key,line in pars:
        part=inv.normalize(line).split()
        if compact:part=list(''.join(part))
        for j,x in enumerate(part,1):
            tokens.append(x);ptr.append((key,j))
    return tokens,ptr

def grams(seq,k=K):
    for i in range(len(seq)-k+1):yield i,tuple(seq[i:i+k])

def index(seq,k=K):
    out=defaultdict(list)
    for i,g in grams(seq,k):out[g].append(i)
    return out

def match(ref,idx,test,k=K):
    # Count all matching starts, not just the first per repeated phrase.
    left=set();right=set();segments=[]
    for j,g in grams(test,k):
        ix=idx.get(g)
        if not ix:continue
        right.add(j);left.update(ix)
        for i in ix:
            if i and j and ref[i-1]==test[j-1]:continue
            n=k
            while i+n<len(ref)and j+n<len(test)and ref[i+n]==test[j+n]:n+=1
            segments.append((n,i,j))
    return sorted(segments,key=lambda x:(-x[0],x[1],x[2])),left,right

def coord(ptr,i):
    a,b=ptr[i]
    return f'{a}.{b}'

def paragraph_coverage(ref,loc,test,tl,segments):
    # All starts have already been matched over the work, including paragraph breaks.
    pairs=defaultdict(set);sites=defaultdict(set)
    for n,i,j in segments:
        for u in range(n):
            a=loc[i+u][0];b=tl[j+u][0]
            pairs[a,b].add(i+u);sites[a].add(i+u)
    lengths=Counter(p[0]for p in loc)
    out={}
    for p in lengths:
        s=sorted([(len(v),b) for (a,b),v in pairs.items()if a==p],reverse=True)
        out[p]=dict(length=lengths[p],covered=len(sites[p]),best=s[0][1] if s else '',
                    best_count=s[0][0] if s else 0,
                    matches=' '.join(b+'='+str(n)for n,b in s))
    return out

def tests():
    x=list('AABCABCXYZ')
    a=match(x,index(x,3),list('ABCABCX'),3)
    assert a[0][0]==(7,1,0)
    assert len(a[1])==len(a[2])==5
    assert not match(x,index(x),x)[0]
    assert stream([('A','باب'),('B','اب ج')])[1][-1]==('B',2)
    assert stream([('A','باب'),('B','اب ج')],True)[1][-1]==('B',3)

def main(collection,brl,out):
    tests()
    rawref={p:v for p,m,v in inv.records(collection,'BH')if p in (DOC,OTHER)}
    parts={p:lines(v)for p,v in rawref.items()}
    parts[BRL]=official(brl)
    ref,rptr=stream(parts[DOC])
    ii=index(ref)
    table=[];blocks=[];over=[];num=0
    def compare(other,pars):
        test,tp=stream(pars)
        seg,left,right=match(ref,ii,test)
        if not seg:return
        n,i,j=seg[0]
        table.append(dict(candidate=other,reference_tokens=len(ref),candidate_tokens=len(test),
                  ref_starts=len(left),other_starts=len(right),runs=len(seg),
                  longest=n,ref_start=coord(rptr,i),ref_stop=coord(rptr,i+n-1),
                  other_start=coord(tp,j),other_stop=coord(tp,j+n-1)))
    for p,m,raw in inv.records(collection,'BH'):
        if p==DOC:continue
        num+=1;compare(p,lines(raw))
    assert num==11660
    compare(BRL,parts[BRL])
    for mode,limit in [('word',K),('letter',40)]:
        rr,rl=stream(parts[DOC],mode=='letter')
        lookup=index(rr,limit)
        rows={a:dict(paragraph=a,unit=mode) for a,line in parts[DOC]}
        for label in [BRL,OTHER]:
            test,tp=stream(parts[label],mode=='letter')
            segments,left,right=match(rr,lookup,test,limit)
            for n,i,j in segments:
                blocks.append(dict(candidate=label,unit=mode,n=n,reference=coord(rl,i),
                       end=coord(rl,i+n-1),other=coord(tp,j),other_end=coord(tp,j+n-1),
                       sha256=sha256(' '.join(rr[i:i+n]).encode()).hexdigest()))
            cov=paragraph_coverage(rr,rl,test,tp,segments)
            for s,r in rows.items():
                c=cov.get(s,dict(length=0,covered=0,best='',best_count=0,matches=''))
                r['length']=c['length']
                for k in ('covered','best','best_count','matches'):r[label+'_'+k]=c[k]
        over.extend(rows.values())
    prints=[]
    for k,p in parts.items():
        for a,t in p:
            ww=inv.normalize(t)
            prints.append(dict(record=k,paragraph=a,words=len(ww.split()),
                  numbers=' '.join(re.findall(r'\d+',digits(t)))if a!='481997171'else '152',
                  sha256=sha256(ww.encode()).hexdigest()))
    table.sort(key=lambda r:(-r['ref_starts'],r['candidate']))
    save(out/'physician-matches.csv',table)
    save(out/'physician-passages.csv',over)
    save(out/'physician-runs.csv',blocks)
    save(out/'physician-fingerprints.csv',prints)
    print(len(table),'including BRL. BH files compared, including empty files:',num,'.')
    for r in table[:6]:print(*[r[k]for k in ('candidate','ref_starts','other_starts','longest','ref_start','other_start')])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
