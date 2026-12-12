"""After seeing the answers, check a shorter rival and count the repeated units."""
from paths import HERE, Path, sys, json, Counter, corpus, normalize, paragraphs, records

def review(f):
    answers=json.load(open(HERE/'answers.json'))
    links=[r for r in answers['results'] if r['method']=='link']
    scores=[]
    for k,w,_ in corpus(f,False):
        for row in links:
            if row['pin']!=k:continue
            z=row['target']-1
            assert z>=2 and w[z]==row['word']
            scores.append([row['row'], w[z-2], int(w[z-2]==w[z])])
    assert len(scores)==len(links)
    p=paragraphs(next(records(f,'BB00005'))[2])[1466]
    text=normalize(p)
    a,b='ظهور مظهر نفسك','ثم ادلاء ظهوره'
    count=text.count(a),text.count(b)
    assert text.endswith((a+' '+b+' ')*count[1]+a)
    paths=json.load(open(HERE/'development.json'))['reversals']
    print(Counter((v[0],v[1]) for v in paths).most_common(5))
    print('PI copies of first and second unit',count)
    print('Lag two, correct rows',[i for i,v,ok in sorted(scores) if ok])
    print('Lag two and chain agree on correctness',all(ok==answers['results'][i-1]['scores'][0] for i,v,ok in scores))

if __name__=='__main__':review(Path(sys.argv[1]))
