"""Whole-word tests of named Arabic figures of speech on the pinned inventory."""
from array import array
from pathlib import Path
import argparse, subprocess, sys, json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'partial-inventory'))
from inventory import records,normalize,paragraphs

DOTS=set('بتثجخذزشضظغفقنيةپچژ')
DEVICES=['words','within','across','reversal']
MODES=['primary','separate_lam_alif','dotless_final_ya']


def properties(w,mode):
    units=w if mode==1 else w.replace('لا','ل')
    bits=[int(c in DOTS) for c in units]
    if mode==2 and w.endswith('ي'):bits[-1]=0
    return (bits[0],bits[-1],int(len(set(bits))==1),int(all(a!=b for a,b in zip(bits,bits[1:]))))


def results():
    return {name:dict(letters=0,count=0,examples=[]) for name in DEVICES}


def keep(best,start,end,n,loc,ws):
    if start==end or n<best['letters']:return
    if n>best['letters']:best.update(letters=n,count=0,examples=[])
    best['count']+=1
    if len(best['examples'])<10:
        best['examples'].append([*loc,start+1,end+1,' '.join(ws[start:end+1])])


def scan(ws,props,loc,out,primary):
    prev=last=-1
    u=v=g=0
    lengths=[0]
    for w in ws:lengths.append(lengths[-1]+len(w))
    x,y,z,r=out.values()
    for i,w in enumerate(ws):
        a,b,same,mixed=props[w]
        if same:
            if prev!=1-a:u=i
            prev=a
            keep(x,u,i,lengths[i+1]-lengths[u],loc,ws)
        else:prev=-1
        if mixed:
            if last<0:v=i
            if last!=1-a:g=i
            last=b
            keep(y,v,i,lengths[i+1]-lengths[v],loc,ws)
            keep(z,g,i,lengths[i+1]-lengths[g],loc,ws)
        else:last=-1
    if not primary:return
    letters=''.join(ws)
    edges={n:i for i,n in enumerate(lengths)}
    # Expand around odd and even centres independently from the C++ calculation.
    for c in range(3,len(letters)-3):
        for i,j in ((c-1,c+1),(c-1,c)):
            while i>=0 and j<len(letters) and letters[i]==letters[j]:
                if j-i>=6 and j-i+1>=r['letters'] and i in edges and j+1 in edges:
                    s=letters[i:j+1]
                    if len(set(s))>=4:
                        assert s==s[::-1]
                        keep(r,edges[i],edges[j+1]-1,len(s),loc,ws)
                i-=1;j+=1


def check():
    def demo(s,mode=0):
        w=normalize(s).split()
        d=results()
        scan(w,{v:properties(v,mode) for v in w},('example',1),d,True)
        return [o['letters'] for o in d.values()]
    assert demo('أخلاق سيدنا تحب وبعقوته تلب')[1]==23
    assert demo('أخلاق سيدنا تحب وبعقوته تلب',1)[1]<23
    assert demo('في دار بنت')[0]==8
    assert demo('في دار مال')[0]==5
    assert demo('بم بم')[2]==4 and demo('بم مب')[2]==0
    assert demo('كل في فلك')[3]==7 and demo('ربك فكبر')[3]==7
    assert demo('ربك كبر')[3]==0 and demo('ا ب ا ب ا ب ا')[3]==0


def run(folder,exe):
    check()
    ids={}; data=array('i'); assert data.itemsize==4
    authors=['BB','BH']
    count={a:dict(records=0,paragraphs=0,words=0) for a in authors}
    for k,m,raw in records(folder):
        a=k[:2]; count[a]['records']+=1
        for p in paragraphs(raw):
            ws=normalize(p).split()
            count[a]['paragraphs']+=1
            count[a]['words']+=len(ws)
            if len(ws)<2:continue
            data.extend([authors.index(a),len(ws)])
            data.extend(ids.setdefault(w,len(ids)) for w in ws)
    packed=array('i',[len(ids)])
    for w in ids:
        packed.extend(properties(w,0))
        packed.append(len(w));packed.extend(map(ord,w))
    packed.extend(data)
    child=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    child.stdin.write(packed.tobytes());child.stdin.close()
    del data,packed
    etc=authors+['BH00564.5-6']
    output={a:{} for a in etc}
    for i,mode in enumerate(MODES):
        props={w:properties(w,i) for w in ids}
        obj={a:results() for a in etc}
        for k,m,raw in records(folder):
            for j,p in enumerate(paragraphs(raw),1):
                ws=normalize(p).split()
                if len(ws)<2:continue
                scan(ws,props,(k,j),obj[k[:2]],i==0)
                if k=='BH00564' and j in (5,6):scan(ws,props,(k,j),obj[etc[-1]],i==0)
        for a,o in obj.items():
            if i:del o['reversal']
            output[a][mode]=o
        print(mode,{a:[s['letters'] for s in o.values()] for a,o in obj.items()},flush=True)
    rr=[list(map(int,s.split())) for s in child.stdout.read().decode().splitlines()]
    assert child.wait()==0 and len(rr)==398
    for i,a in enumerate(authors):
        runs=rr[199*i:199*i+199]
        for j,name in enumerate(DEVICES):
            best=output[a]['primary'][name]
            assert best['letters']==runs[0][j]
            totals=[]
            for b,base in enumerate(('words','pairs')):
                simulated=[r[j] for r in runs[1+b*99:100+b*99]]
                totals.append(sum(n>=best['letters'] for n in simulated))
                best[base]=dict(at_least=totals[-1],maxima=simulated)
            best['adjusted']=min(1,(max(totals)+1)*8/100)
    return dict(counts=count,measurements=output)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('collection',type=Path)
    parser.add_argument('executable',type=Path)
    parser.add_argument('--create',action='store_true')
    args=parser.parse_args()
    out=run(args.collection,args.executable.resolve())
    dest=HERE/'results.json'
    if args.create:
        with dest.open('x') as fp:fp.write(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    else:assert json.loads(dest.read_text())==out
