"""Secondary replay after exact whole-volume duplicate detection.
python3 -B twice.py PRIVATE_SCAN_DIR RAW DOCS OUTPUT FRESH_PRIVATE_FOLDER
"""
from bisect import bisect_right
from collections import defaultdict
from itertools import accumulate
from pathlib import Path
from shutil import copyfile
import json,subprocess,sys

from gather_sites import HERE,read,write,locate,notes
from hidden import hits
from parts import queries
from titles import label
from reject import run
from novelty import review


def trim(src,dst,docs):
    dst.mkdir(parents=True)
    counts=[]
    halves={}
    for f in ['records.tsv','coordinates.tsv','witness-manifest.tsv']:
        copyfile(src/f,dst/f)
    with (dst/'witnesses.tsv').open('w') as out:
        for line in (src/'witnesses.tsv').open():
            name,f,text=line.rstrip('\n').split('\t')
            tokens=text.split()
            n=len(tokens)
            k=n//2
            if n%2==0 and tokens[:k]==tokens[k:]:
                tokens=tokens[:k]
                halves[name]=tokens
            counts.append(dict(volume=name,before=n,retained=len(tokens)))
            out.write(name+'\t'+f+'\t'+' '.join(tokens)+'\n')
    assert list(halves)==['65'] and len(halves['65'])==22063
    # The duplicated runs are already detectable as byte strings before
    # conversion. This does not identify which Word version/layer caused it.
    source=(docs/'typed65.doc').read_bytes()
    examples=[]
    for s,key in [('شماره 65','heading'),('اين مجموعه با اجازه','preface'),
                  ('سطر هشتم','eighth line'),('على مهاجرها الف سلام','ending')]:
        b=s.encode('utf-16le')
        assert source.count(b)==2
        examples.append(dict(probe=key,first=source.find(b),last=source.rfind(b)))
    return counts,examples,halves


def locate_half(folder,raw,tokens):
    p=queries(raw)[1]
    coords=[tuple(int(r[k]) for k in ['word_offset','page','paragraph'])
            for r in read(folder/'prep/coordinates.tsv') if r['witness']=='65' and int(r['word_offset'])<len(tokens)]
    ix=list(accumulate(map(len,tokens),initial=0))
    candidates=defaultdict(list)
    for t in hits(p,''.join(tokens)):candidates[t['item']].append(t)
    rows=[]
    for i,group in candidates.items():
        group.sort(key=lambda t:-t['match'])
        best=group[0]['match']
        rival=group[1]['match'] if len(group)>1 else 0
        t=group[0]
        k=max(0,bisect_right(ix,t['start'])-1)
        page=coords[bisect_right(coords,(k,10**9,10**9))-1][1]
        rows.append(dict(volume=65,segment=i,id=label(i),match=best,runner=rival,word=k,page=page,
                         secure=int(best>=5 and best>2*rival and t['width']>=18)))
    print('Located',len(rows),'with',sum(r['secure'] for r in rows),'secure',flush=True)
    return sorted(rows,key=lambda r:r['word'])


def main(folder,raw,docs,out,test):
    assert not test.exists()
    out.mkdir(exist_ok=True,parents=True)
    src=folder/'prep'
    dst=test/'prep'
    counts,examples,halves=trim(src,dst,docs)
    places=locate_half(folder,raw,halves['65'])
    for name,rows in [('halves',counts),('before-conversion',examples),('p65',places)]:
        write(out/(name+'.csv'),' '.join(rows[0]),rows)
    cmd=[folder/'bridge',dst/'records.tsv',dst/'witnesses.tsv',test/'leads.tsv']
    summary=subprocess.run(cmd,check=True,capture_output=True,text=True).stderr
    print(summary,flush=True)
    run(dst,test/'leads.tsv',test/'reductions')
    review(dst/'records.tsv',dst/'witnesses.tsv',test/'reductions/eligible.tsv',test/'review.tsv')
    revised=list(locate(test))
    if not revised:raise ValueError('no sites')
    write(out/'locations.csv',' '.join(revised[0]),revised)
    key=lambda r:(str(r['volume']),r['pin'],int(r['start']),int(r['end']))
    previous={key(r) for r in read(HERE/'audit/sites.csv')}
    now={key(r) for r in revised}
    assert len(now)==len(revised)
    new=[r for r in revised if key(r) not in previous]
    notes(test,new,test/'new.txt')
    report=dict(log=summary.splitlines(),gates=json.loads((test/'reductions/counts.json').read_text()),
                required=len(previous),retained=len(now&previous),new=sorted(now-previous),
                missing=sorted(previous-now))
    (out/'summary.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(report)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
