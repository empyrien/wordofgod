"""Account for the one missed pair and check recognition and duplicate input.
python3 -B halves_edition.py SOURCES OUT
Does not alter the reference poem, marks or acceptance test.
"""
from halves_check import source,sources,read,write,strip,edits,digest,Path,sys,Counter
from hashlib import sha256
from collections import defaultdict


def main(data,out):
    panels=sources(data,out)
    extra=['ولا أعارتك ثوبي عبرة وضنى','ذكرى الخيام وذكرى ساكن الخيم']
    # Read from the page itself. No OCR substitutions accepted.
    for name,expected in [
            ('n92','debe352922842ea5c656adf2fdd3303f22f0ef7ba2788d5dc225ee1c12f6a149'),
            ('marz','f7b0efead6817e68019094fb87ea137efc8e8734eeaaa1aa723fd6ae6ef11b28')]:
        assert sha256((data/f'halves-{name}.pdf').read_bytes()).hexdigest()==expected
    failed=[r for r in read(out/'halves-comparisons.csv')if not int(r['found'])]
    assert len(failed)==1 and failed[0]['label']=='B' and failed[0]['first']=='11'
    p=panels['B']
    for old,add in zip((p[10][0],p[11][1]),extra):
        x=''.join(old);y=''.join(strip(add))
        assert x==y
        print('external match',len(x),edits(x,y),digest(x))
    deck=read(out/'halves-deck.csv')
    answers={r['item']:r for r in read(out/'halves-blind.csv')}
    records=[];seen=Counter();across=Counter();active=Counter()
    for d in deck:
        a=answers[d['item']]
        t=d['poem'];p=panels[t]
        i=int(d['line'])-1;side=int(d['reversed']);z=a['values']
        x=' '.join(p[i][0][::(-1 if side else 1)])
        o=[int(k)-1 for k in d['options'].split()]
        b=tuple(' '.join(p[k][1])for k in sorted(o))
        seen[t,side,x,b]+=1
        active[t,side,x]+=1
        for opt in b:across[x,opt]+=1
        assert len(o)==int(d['n'])
        if side:continue
        m=z!='-'
        records.append(dict(poem=t,shift=i%2,line=i+1,item=d['item'],recognized=int(a['recognition']=='R'),
            used=int(m),original=int(z[o.index(i)])if m else '',
            outer=int(z[o.index(i+1)])if m else '',accepted=z.count('1'),n=len(o)))
    print('runs',sum(seen.values()),len(seen),'openings within panel',len(active),
          'all pairs',sum(across.values()),'different pairs',len(across))
    assert max(seen.values())==1
    write(out/'halves-recognition.csv',records)
    for p in panels:
        rows=[r for r in records if r['poem']==p and not r['shift']]
        print(p,len(rows),sum(r['used']for r in rows),sum(r['recognized']for r in rows))
    assert sum(across.values())==2000


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
