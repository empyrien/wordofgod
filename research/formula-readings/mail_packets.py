"""Assemble comparison packets locally. python3 -B mail_packets.py OUT PRIVATE"""
import csv,json,sys
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
from food import write

def main(d,tmp):
    loc=defaultdict(list)
    for tag,p,x,txt in json.loads((tmp/'mail-context.json').read_bytes()):
        if tag in ('past-now','pivot'):loc[tag,p].append((x,txt.split()))
    table=[];included=0
    for mode,key,prefix in [('times','past-now','C'),('negatives','pivot','P')]:
        patterns=[]
        known={(r['work'],r['pivot'if mode=='negatives'else'tablet']):r
               for r in csv.DictReader((d/('mail-'+mode+'.csv')).open())}
        for tag,pin in sorted(loc):
            if tag!=key:continue
            group=loc[tag,pin];seq=[];ids=[]
            for x,part in group:
                h=sha256(' '.join(part).encode()).hexdigest()
                assert known[pin,x]['sha256']==h
                n=next((i for i in range(min(len(seq),len(part)),19,-1)if seq[-i:]==part[:i]),0)
                if not n and seq:patterns.append((pin,seq,ids));seq=[];ids=[]
                seq.extend(part[n:]);ids.append((x,part));included+=1
            patterns.append((pin,seq,ids))
        files=defaultdict(list)
        for ix,(pin,words,ids)in enumerate(patterns,1):
            band=(ix-1)%3
            label=prefix+str(1000+ix)
            chunk=' '.join(words)
            assert all(' '.join(part)in chunk for _,part in ids)
            offsets=' '.join(x for x,_ in ids)
            flag=sum(bool(known[pin,x].get('tablets'))for x,_ in ids)
            table.append(dict(id=label,condition=key,work=pin,starts=offsets,anchors=len(ids),
                     with_tablet=flag if prefix=='P'else'',band=band,words=len(words),
                     sha256=sha256(chunk.encode()).hexdigest()))
            files[band].append(label+' '+chunk)
        for i,items in files.items():
            (tmp/(prefix+str(i)+'.txt')).write_text('\n'.join(items)+'\n')
            print(prefix,i,len(items),sum(len(x.split())-1 for x in items))
    assert included==595
    write(d/'mail-packets.csv',table)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
