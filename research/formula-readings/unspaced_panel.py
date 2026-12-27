"""One blind review of the eight outputs and two types of length-matched controls.
python3 -B unspaced_panel.py OUT PRIVATE
"""
from unspaced import Path,sys,read,write,random,digest


def run(out,private):
    rows=read(private/'unspaced-words.csv')
    scores=read(out/'unspaced.csv')
    rand=random.Random(12931)
    picks=list(range(8))
    for i in range(8):
        for j,arm in enumerate(('ordinary','shuffled')):
            q=[k for k,r in enumerate(rows)if r['kind']==arm and
               r['tag'].startswith(f"C{i+1}."+('ar'if(i+j)%2==0 else 'fa')+".")]
            assert len(q)==20
            picks.append(rand.choice(q))
    rand.shuffle(picks)
    data=[]
    with (private/'unspaced-questions.txt').open('w')as f:
        for i,k in enumerate(picks,1):
            code='R%02d'%i
            s=rows[k]['text']
            assert digest(s)==scores[k]['sha256']
            print(code,s,file=f)
            data.append(dict(code=code,tag=rows[k]['tag'],arm=rows[k]['kind'],
                             n=len(s),sha256=digest(s)))
    write(out/'unspaced-panel.csv',data)
    scores=read(Path(__file__).parent/'data/unspaced-reader.csv')
    results={q['id']:q for q in scores}
    assert len(results)==len(scores)==len(data)==24
    for q,k in zip(data,picks):
        z=results[q['code']]
        if z['answer']=='YES':
            s=rows[k]['text'];pieces=[];start=0
            for n in map(int,z['lengths'].split()):
                pieces.append(s[start:start+n]);start+=n
            assert start==len(s) and digest(s)==z['unspaced_sha256']
            assert digest(' '.join(pieces))==z['spaced_sha256']
        else:assert z['answer']=='NO'and not z['lengths']
        assert (z['answer']=='YES')==(q['arm']=='ordinary')


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
