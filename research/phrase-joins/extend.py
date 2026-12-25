"""Blinded continuation packet and source audit for the one double-clear opening."""
from collections import Counter,defaultdict
import csv,json,sys
from pathlib import Path
import hashlib

HERE=Path(__file__).resolve().parent
def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

def prepare(raw,src,out):
    out.mkdir()
    with (src/'cards.tsv').open() as f:
        cards={r['card']:r['text'] for r in csv.DictReader(f,delimiter='\t')}
    key=json.loads((src/'key.json').read_text())
    selected=key['C0084']['members'][0]
    assert selected['arm']=='cento' and selected['iid']=='IT0073'
    other=json.loads((src/'withheld.json').read_text())[selected['iid']]
    full=cards['C0084']+' '+other['continuation_text']
    assert len(full.split())==24
    with (raw/'records.csv').open() as f:
        eligible={r['pin'] for r in csv.DictReader(f) if r['pin']==r['family'] and r['lang']=='ar'}
    pieces={}
    with (raw/'forms.tsv').open() as f:
        for line in f:
            pin=line.partition('\t')[0]
            if pin in eligible and pin not in pieces:
                _,j,*words=line.rstrip('\n').split('\t')
                if len(words)>=24:
                    pieces[pin]=(j,words[:24])
    pins=sorted(pieces,key=lambda x:digest('extra-clauses-v1/'+x))[:16]
    deck=[('candidate','IT0073',full)]
    for i,k in enumerate(pins):
        end=k if i<8 else pins[8+(i-7)%8]
        j,a=pieces[k]
        b,c=pieces[end]
        deck.append(('intact' if i<8 else 'crossed',f'{k}.{j} {end}.{b}',' '.join(a[:16]+c[16:])))
    ordered=sorted(deck,key=lambda q:digest('extra-clauses-cards/'+q[1]))
    with (out/'lookup.csv').open('x',newline='') as f:
        log=csv.writer(f,lineterminator='\n')
        log.writerow(['id','role','source','sha256'])
        for i,(kind,k,text) in enumerate(ordered,1):
            log.writerow([i,kind,k,digest(text)])
    for label in ('d1','d2'):
        p=out/label;p.mkdir()
        (p/'read.txt').write_bytes((HERE/'extend.txt').read_bytes())
        (p/'cards.txt').write_text(''.join(f'{i} {x[2]}\n' for i,x in enumerate(ordered,1)))


def check(raw,src,out):
    with (src/'coordinates.tsv').open() as f:
        pieces=[r for r in csv.DictReader(f,delimiter='\t') if r['internal_id']=='IT0073']
    assert len(pieces)==6
    want={r['pin'] for r in pieces}
    rows={}
    with (raw/'records.tsv').open() as f:
        for line in f:
            if line.partition(' ')[0] in want:
                pin,_,_,_,n,*rest=line.split()
                rows[pin]=[0]+list(map(int,rest[:int(n)])),rest[int(n)+1:]
    original=[]
    for r in pieces:
        ends,data=rows[r['pin']]
        start=ends[int(r['paragraph'])-1]+int(r['start_word'])-1
        original.extend(data[start:start+4])
    assert len(original)==24
    spans={'opening':original[:16],'whole':original}
    for j in range(4,24,4):
        spans['two_'+str(j)]=original[j-1:j+1]
        spans['eight_'+str(j)]=original[j-4:j+4]
    tagged=defaultdict(list)
    for k,span in spans.items():
        tagged[span[0]].append((k,span))
    counts=Counter()
    records=defaultdict(set)
    total=0
    with (raw/'records.tsv').open() as f:
        for line in f:
            pin,family,_,_,n,*rest=line.split()
            stream=rest[int(n)+1:]
            total+=len(stream)
            for j,x in enumerate(stream):
                for k,span in tagged.get(x,()):
                    if stream[j:j+len(span)]==span:
                        counts[k]+=1
                        records[k].add(family)
    report={'words':total,'pieces':pieces,'occurrences':{k:[counts[k],len(records[k])] for k in spans}}
    with (out/'coverage.json').open('x') as f:
        json.dump(report,f,indent=2,sort_keys=True)
        f.write('\n')
    print(total,report['occurrences'])


if __name__=='__main__':
    {'prepare':prepare,'check':check}[sys.argv[1]](*map(Path,sys.argv[2:]))
