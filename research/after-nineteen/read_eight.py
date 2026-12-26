"""Grade the fixed eight-word comparison. Regenerate all labels from the source.
python3 -B read_eight.py RAW OUTPUT
"""
from shared import table,prepare,packets,HOST,words,HERE,write,defaultdict,Path,sys,Counter


def main(raw,out):
    chosen=prepare(raw)[-1]
    forms=words(raw,{HOST})[HOST]
    d=defaultdict(dict)
    reads={(j,r['key']):r for j in 'AB' for r in table(HERE/f'judgments/eight{j}.csv')}
    keys=[]
    for row,_ in packets(chosen,forms):
        j,k,kind,pos,sha=row
        keys.append(row)
        r=reads[j,k]
        score=int(r['grade'])
        assert score in range(4)
        d[kind,pos][j]=k,score
    assert len(keys)==len(reads)==len(set(r[1] for r in keys))==2*len(d)==96
    data=[]
    counts=defaultdict(Counter)
    for (kind,pos),pair in sorted(d.items()):
        a,x=pair['A']
        b,y=pair['B']
        record=dict(n=1,A=int(x==3),B=int(y==3),both3=int(min(x,y)==3),both2plus=int(min(x,y)>=2))
        counts[kind].update(record)
        data.append([kind,pos,a,b,x,y,int(min(x,y)==3)])
    for k,c in counts.items():print(k,dict(c))
    out.mkdir()
    write(out,'key','judge key type one_based_words sha256',keys)
    write(out,'results','type one_based_words keyA keyB A B both3',data)
    write(out,'counts','type n A B both3 both2plus',[[k,*c.values()] for k,c in sorted(counts.items())])


if __name__=='__main__':
    if not __debug__:raise ValueError('Keep assertions enabled')
    main(*(Path(p) for p in sys.argv[1:]))
