"""Compare best twelve-word and forty-letter selections with four identical
searches after disruption and two intact samples plus a second copy.
python3 -B hear.py RAW PRIVATE CHANNEL-OUTPUT
"""
from pathlib import Path
import random,sys
from columns import SEED,WIDTH,PIN,read,write,display
from springs import fold
from descriptions import records

RUBRIC="""Independently rate each line as Persian or Arabic prose. The left half of each line
is followed immediately by the right half. No known words or topics are expected.
One set has spaces, the other has only letters. You may add spaces where there are
none and mentally supply vowel marks. Do not reorder, add or delete any letters
or words, or supply missing material. Either end may fall inside a sentence and
either end of the unspaced samples may cut a word. Give two binary judgments
for each line. A = can you read virtually the whole left side as connected
language (allow partial edges)? B = does that very thought continue across
the boundary through virtually the whole right side? If A is zero, B is zero.
Apparent vocabulary, short collocations or a common formula inside a longer
disconnected sequence do not suffice. For a yes give the segmentation or syntax
and a brief gloss. Give a brief reason for each no. Use the same standard for
every sample. This is historical language research. You have no information
about which samples were drawn from which source, so do not guess the origin.
Respond as one line per label, in the form W1 1 0 explanation. Do not write files.
"""


def main(raw,private,out):
    probes=read(out/'plants.csv')
    controls={}
    for r in probes:controls.setdefault((r['read'],r['lang']),(r['id'],int(r['source_start'])))
    need={h for h,i in controls.values()}
    truth={h:[t for p,i,t in line] for h,line in records(raw) if h in need}
    table=[]
    notes=[]
    rng=random.Random(SEED+182)
    for kind,n in WIDTH.items():
        z=[]
        for line in (private/f'choices-{kind}.txt').read_text().splitlines():
            rule,b,c,k,t=line.split(' ',4)
            if rule=='blocks' and b=='0':continue
            z.append(('body' if b=='0' else rule,PIN,b,c,k,t))
        for lg in ['ar','fa']:
            h,i=controls[kind,lg]
            v=truth[h] if kind=='word' else ''.join(truth[h])
            x=v[i-1:i-1+n*2]
            assert len(x)==2*n
            z.append(('intact_'+lg,h,'','',i,display(kind,x[:n])+' | '+display(kind,x[n:])))
        r,=[v for v in read(out/'tests.csv') if v['copy']=='83' and v['read']==kind and
             v['test']=='local' and v['null']=='free']
        col,k=int(r['win']),int(r['begin'])
        s=(private/f'83-{kind}-0.txt').read_text().splitlines()[col-1].split(' ',1)[1]
        x=(s.split() if kind=='word' else s)[k-1:k-1+n*2]
        assert len(x)==2*n
        z.append(('alternate_copy','83','0',col,k,display(kind,x[:n])+' | '+display(kind,x[n:])))
        assert len(z)==len(set(v[5] for v in z))==8
        rng.shuffle(z)
        for j,(arm,h,b,col,k,s) in enumerate(z,1):
            label=kind[0].upper()+str(j)
            table.append(dict(item=label,arm=arm,id=h,draw=b,channel=col,position=k))
            notes.append(label+' '+s)
    (private/'question.txt').write_text(RUBRIC+'\n'+'\n'.join(notes)+'\n')
    write(out/'key.csv',' '.join(table[0]),table)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
