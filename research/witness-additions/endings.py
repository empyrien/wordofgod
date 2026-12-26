"""A repeated word ending could account for an exact short reading.
python3 -B endings.py PRIVATE_SCAN_DIR BASE NEW RAW OUT [PRIVATE_NOTES]
Original readings stay out of all output tables. Run with assertions enabled.
"""
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import json, string, sys

from gather_sites import read, write, letters, doc_words, HERE
from novelty import read as encoded
sys.path.insert(0,str(HERE.parent/'long-additions'))
from current import dataset, inv, forms, NEW

FLANK=40
MIN_REPEAT=8

def events(v,s,starts):
    """At least eight repeated letters. The cut, end and both suffix starts
    have to be whole word boundaries. Word spacing inside an ending may vary."""
    offsets=set(starts)
    for hi in range(3,len(starts)):
        b=starts[hi]
        if b+FLANK>len(s):break
        tail=s[b-MIN_REPEAT:b]
        for lo in range(max(0,hi-11),hi-2):
            a=starts[lo]
            if a<FLANK or b-a<MIN_REPEAT+4 or s[a-MIN_REPEAT:a]!=tail:
                continue
            length=MIN_REPEAT
            while length<min(b-a,a) and s[a-1-length]==s[b-1-length]:
                length+=1
            allowed=[k for k in range(MIN_REPEAT,length+1) if a-k in offsets and b-k in offsets]
            if not allowed:continue
            k=max(allowed)
            if b-a-k<4:continue
            # Additional material must be distinctive. No pure repetition
            # of the matched ending, even when three or more copies fit.
            if any((b-a)%q==0 and s[a:b]==s[a-q:a]*((b-a)//q) for q in allowed):continue
            little=s[a-FLANK:a]+s[b:b+FLANK]
            whole=s[a-FLANK:b+FLANK]
            assert whole[:FLANK]+whole[-FLANK:]==little
            yield little,whole,(v,lo,hi,a,b,k,len(allowed))

def lookup(queries,seqs):
    # All exact occurrences, including overlapping ones. Only seeds of the
    # short forms need a linear sweep. Other lookups are for positive forms.
    index=defaultdict(list)
    for u in sorted(set(queries)):
        index[u[:16]].append(u)
    locations=defaultdict(list)
    for ident,seq in seqs:
        for i in range(len(seq)-2*FLANK+1):
            for u in index.get(seq[i:i+16],()):
                if seq.startswith(u,i):locations[u].append((ident,i+FLANK))
    return locations

def checks():
    def test(words):
        a=['x'*40]+words+['y'*40]
        return list(events('test',''.join(a),list(accumulate(map(len,a),initial=0))))
    for n in range(2,13):
        found=test(['abcdefghi']+['pq'+str(j) for j in range(n-1)]+['abcdefghi'])
        assert bool(found)==(3<=n<=11)
    assert not test(['abcdefg','xx','yy','abcdefg'])
    assert not test(['abcdefghi','x','yy','abcdefghi'])
    assert not test(['Zabcdefghi','ab','cc','Qabcdefghi'])
    assert not test(['abcdefghi','abcdefghi','abcdefghi','abcdefghi'])
    a=test(['abcd','efgh','ijkl','mnop','abcdefgh'])
    assert len(a)==1 and a[0][2][-2]==8
    small,full,_=a[0]
    assert len(lookup([small],[('p',small+'Q'+small),('q',full)])[small])==2

def current(prep,base,new):
    old,exc0,_=dataset(base,False)
    changed,exc1,_=dataset(new,True)
    assert exc0==exc1
    hashes=json.loads((HERE.parent/'long-additions/current/hashes.json').read_text())
    assert all(sha256((new/f).read_bytes()).hexdigest()==v for f,v in hashes.items())
    alphabet=''.join(chr(x) for x in range(ord('ء'),ord('غ')+1))+''.join(chr(x) for x in range(ord('ف'),ord('ي')+1))+'پچژگ'
    conv=str.maketrans(dict(zip(alphabet,string.ascii_letters+string.digits)))
    fresh={h:''.join(letters(w) for p in inv.paragraphs(text) for w in forms(p)).translate(conv)
           for h,text in changed.items() if old.get(h)!=text}
    seqs={h:s for h,f,s,idx in encoded(prep/'records.tsv')}
    assert set(seqs)<=set(old)
    assert len(fresh)==24 and set(old)<=set(changed)
    return seqs,fresh

def refs(hits):
    return '|'.join(str(h)+'@'+str(i) for h,i in hits)

def rank_key(row):
    return (-row['volumes'],-row['suffix'],-row['other_letters'],row['pin'],row['cut'],row['case'])

def select(rows):
    chosen=[]
    seen=Counter()
    for r in sorted(rows,key=rank_key):
        who=r['pin'][:2]
        if who not in {'BH','BB'} or seen[who]>=2:continue
        if any(t['pin']==r['pin'] and abs(t['cut']-r['cut'])<2*FLANK for t in chosen):continue
        seen[who]+=1
        chosen.append(r)
    return chosen

def main(folder,base,new,raw,out,notes=None):
    checks()
    prep=folder/'prep'
    evidence=defaultdict(list)
    scan={}
    for v,f,s,ix in encoded(prep/'witnesses.tsv'):
        scan[v]=s
        for small,whole,event in events(v,s,ix):
            evidence[small,whole].append(event)
    old,fresh=current(prep,base,new)
    which=lookup([x for x,y in evidence],list(old.items())+list(fresh.items()))
    keep=[pair for pair in evidence if which.get(pair[0])]
    # Evaluate the two editions separately even where a text has changed.
    olds=lookup([x for x,y in keep],old.items())
    news=lookup([x for x,y in keep],{**old,**fresh}.items())
    full=lookup([y for x,y in keep],old.items())
    full_new=lookup([y for x,y in keep],{**old,**fresh}.items())
    longvol=lookup([y for x,y in keep],scan.items())
    shortvol=lookup([x for x,y in keep],scan.items())
    priors=defaultdict(list)
    for a in read(HERE/'audit/sites.csv'):
        priors[a['volume']].append((int(a['earliest']),int(a['latest']),a['site']))
    coords=defaultdict(list)
    for r in read(prep/'coordinates.tsv'):
        coords[r['witness']].append((int(r['word_offset']),int(r['page']),int(r['paragraph'])))
    def where(v,n):
        z=coords[v]
        return z[bisect_right(z,(n,10**12,10**12))-1][1:]
    rows=[]
    places=[]
    omitted=[]
    for x,y in sorted(keep):
        if not olds[x]:continue
        history=sorted(evidence[x,y],key=lambda r:(int(r[0]),r[1]))
        repeated={h for h,i in full[y]}
        n=len({h for h,i in longvol[y]})
        z=max(i[-2] for i in history)
        for pin,i in olds[x]:
            if pin in repeated:
                omitted.append(dict(pin=pin,cut=i,prior_long=refs(full[y])))
                continue
            key='E%04d'%(len(rows)+1)
            rows.append(dict(case=key,pin=pin,cut=i,volumes=n,suffix=z,other_letters=len(y)-2*FLANK-z,
                             placements=len(history),short_pi=refs(olds[x]),long_pi=refs(full[y]),
                             short_current=refs(news[x]),long_current=refs(full_new[y]),
                             short_doc=refs(shortvol[x]),long_doc=refs(longvol[y])))
            for v,a,b,l,r,k,choices in history:
                page,para=where(v,a)
                page2,para2=where(v,b-1)
                names='|'.join(t for q,p,t in priors[v] if min(p,b)>max(q,a))
                places.append(dict(case=key,volume=v,start=a,end=b,words=b-a,suffix=k,
                                   ties=choices,letter_start=l,letter_end=r,page=page,page_end=page2,
                                   paragraph=para,paragraph_end=para2,overlap=names))
    chosen=select(rows)
    assert len(chosen)==sum(min(2,sum(r['pin'].startswith(who) for r in rows)) for who in ('BB','BH'))
    stats=dict(revision=NEW,events=sum(map(len,evidence.values())),distinct=len(evidence),
               repeated_exclusions=len(omitted),rows=len(rows),placements=len(places),
               current_only=sum(not olds[x] for x,y in keep),selected=[r['case'] for r in chosen],
               by_author=Counter(r['pin'][:2] for r in rows),several=sum(r['volumes']>1 for r in rows),
               old_overlap=sum(bool(r['overlap']) for r in places))
    print(stats)
    out.mkdir(exist_ok=True)
    (out/'summary.json').write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n')
    if rows:
        write(out/'all.csv',' '.join(rows[0]),rows)
        write(out/'chosen.csv',' '.join(rows[0]),chosen)
        write(out/'places.csv',' '.join(places[0]),places)
    write(out/'repeats.csv','pin cut prior_long',omitted)
    if notes:
        bycase={r['case']:r for r in rows}
        report=defaultdict(list)
        for l in (raw/'forms.tsv').open():
            if not l.strip():continue
            h,p,*tokens=l.split()
            if any(h==r['pin'] for r in rows):
                report[h].extend((p,w)for w in tokens if letters(w))
        docs={r['witness']:Path(r['docx']) for r in read(prep/'witness-manifest.tsv')}
        words={}
        with notes.open('w') as f:
            for r in places:
                h=bycase[r['case']]
                v=r['volume']
                if v not in words:words[v]=list(doc_words(docs[v]))
                w=words[v]
                a,b=r['start'],r['end']
                ix=report[h['pin']]
                p=bisect_right(list(accumulate((len(letters(t)) for _,t in ix),initial=0)),h['cut'])-1
                print(r['case'],h['pin'],ix[p][0],v,r['page'],r['paragraph'],file=f)
                print(' '.join(t for _,t in ix[max(0,p-11):p]),'|',' '.join(t for _,t in ix[p:p+11]),file=f)
                print(' '.join(w[a-11:a]),'|',' '.join(w[a:b]),'|',' '.join(w[b:b+11]),file=f)
                print(file=f)


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*map(Path,sys.argv[1:]))
