"""Count realized maps, overlaps, exact recoveries and control maxima. No raw readings.
python3 -B steer_audit.py RAW OUT [fixed]
"""
from steered import run,MAPS,VALUES,TOKENS,np,SEED
from study import primary,value
from collections import Counter
import json,sys
from pathlib import Path


class Trace:
    def add(self,C,W,res,B):
        self.fits=[]
        self.works=Counter(C.meta[w][0][:2]for w in W)
        self.families=len(set(C.meta[w][1]for w in W))
        self.maps=[int(sum(np.sum(res[w][2][j])for w in W))for j in range(len(MAPS))]
        self.count=sum(self.maps)
        self.null=[round(float(a),6)for a in B.max(0)]
        self.by_author={}
        for name in self.works:
            rows=np.array([C.meta[w][0][:2]==name for w in W])
            b=B[rows].max(0)
            self.by_author[name]=float((b>=b[0]).mean())

    def sample(self,C,w,m,z,put,j):
        v=[VALUES[i] for i in C.val[z[np.array(put)[1:]-1]]]
        self.fits.append(dict(author=C.meta[w][0][:2],map=[VALUES[i]for i in MAPS[m]],
                 used=sorted(set(v)),scan=float(j[1]),jumble=float(j[2]),
                 common=len(set(j[3])&set(put)),exact=int(j[0] and j[3]==put),
                 close=int(j[0] and len(set(j[3])&set(put))>=25)))

    def end(self,C,w,pos,m):
        y=np.array(pos)
        mark=C.meta[w][3]+y-1
        decision=C.cls[C.ids[mark[:-1]+1]]
        choices=C.val[C.ids[mark[1:]]]
        assert np.array_equal(choices,MAPS[m][decision])
        assert (np.diff(mark)>=2).all()
        ix=np.flatnonzero((C.fam[C.wk]==C.fam[w])&~C.end)
        pairs=set(zip(C.ids[ix].tolist(),C.ids[ix+1].tolist()))
        output=C.ids[mark+1].tolist()
        links=list(zip(output,output[1:]))
        self.best=dict(states=[int(k)for k in np.bincount(decision,minlength=3)],
              next_values={str(v):int(np.sum(choices==i))for i,v in enumerate(VALUES)},
              gaps_min=int(np.min(np.diff(mark))),gaps_ge19=int(np.sum(np.diff(mark)>=19)),
              distinct=len(set(links)),seen_adjacent=sum(x in pairs for x in links),
              marker_followers=int(np.sum(C.val[C.ids[mark+1]]>=0)))


def main(raw,out,mode='ordinary'):
    assert mode in ('ordinary','fixed')
    stats=Trace()
    result=run(primary(raw),value,protect=(mode=='fixed'),trace=stats)
    result.pop('cpu_s',None)
    result.pop('follower_positions',None)
    counts=dict(result=result,detail=vars(stats))
    (out/('steered-'+mode+'.json')).write_text(json.dumps(counts,indent=2,sort_keys=True)+'\n')
    print(mode,result,stats.works,stats.best,stats.count,sum(x['exact']for x in stats.fits),flush=True)


if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]),*sys.argv[3:])
