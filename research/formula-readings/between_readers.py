"""Make three sets of original-language joins, without disclosing the source conditions.
python3 -B between_readers.py RAW INBA3_TXT DATA OUT PRIVATE
"""
from between_echoes import datasets, pieces
from breaks import digest,read,write
from pathlib import Path
import sys,random

PROMPT="""Read these pieces of older Arabic as a sequence in the order printed on each line. Treat | as a test point, with ordinary whitespace, no missing material supplied. Judge only the actual words. The ends of the excerpt may be incomplete. Do not restore a familiar passage or skip a difficult point. Can you parse one continuous thought or a natural series of connected sentences across all the interior points?
For each line return: ID, F for continuous sense across the entire sequence (partial outer ends allowed), P for only a readable shorter clause spanning at least one |, N if neither. Then supply a string of exactly one mark for each | from right-to-left in reading order, + if the adjacent pieces connect soundly in context, ? if uncertain, - if broken. Then give the longest range of joined pieces you confidently read (1-3 means first three pieces, 0 for none). End with a short explanation in English of a possible clause or what blocks the reading. Example of form only: R88 P ++-? 1-3 The noun supplies a missing object but the conditional lacks an answer. Nine separate lines, no introduction. At most 45 words per item. Use only these texts, no external tools or sources."""


def make(raw,txt,data,out,private):
    listings=list(datasets(raw,txt))
    selected={(v['witness'],int(v['chapter'])):v for v in read(data/'echo-stretches.csv')
              if v['witness']=='inventory' and int(v['pieces'])>=6 and int(v['kept'])>=12}
    packets=[[],[],[]]
    for key in sorted(selected):
        tag,n=key
        w=next(w for t,j,a,w in listings if (t,j)==key)
        pos=[int(i)-1 for i in selected[key]['positions'].split()]
        actual=pieces(pos)
        sizes=[b-a for a,b in actual]
        rng=random.Random(int(digest('joseph reader first '+str(n)),16))
        def start(k):
            return rng.choice([i for i in range(len(w)-k+1)
                if i+k<=pos[0] or i>pos[-1]])
        shift=start(pos[-1]+1-pos[0])-pos[0]
        other=[(i+shift,j+shift) for i,j in actual]
        begin=start(sum(sizes))
        continuous=[]
        for k in sizes:
            continuous.append((begin,begin+k));begin+=k
        sides=['between','ordinary','intact']
        rng.shuffle(sides)
        for label,regions in zip(['between','ordinary','intact'],[actual,other,continuous]):
            assert [j-i for i,j in regions]==sizes
            text=' | '.join(' '.join(w[i:j])for i,j in regions)
            packets[sides.index(label)].append((digest('sense27 '+label+' '+str(n)),text,label,n,regions))
    rows=[]
    for batch,packet in enumerate(packets,1):
        msgs=[PROMPT]
        assert len(packet)==9
        for j,(_,text,label,n,regions) in enumerate(sorted(packet),1):
            rid=f'R{batch}{j}'
            msgs.append(rid+' '+text)
            rows.append(dict(card=rid,chapter=n,source=label,parts=len(regions),
                spans=' '.join(f'{lo+1}-{hi}'for lo,hi in regions),digest=digest(text)))
        (private/f'joins{batch}.txt').write_text('\n\n'.join(msgs)+'\n')
    write(out/'echo-readers-deck.csv',rows)


if __name__=='__main__':
    root,typed,data,out,private=map(Path,sys.argv[1:])
    make(root,typed,data,out,private)
