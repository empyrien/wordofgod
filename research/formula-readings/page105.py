"""Descriptive geometry of a single witness. No statistical reference distribution."""
from pathlib import Path
from itertools import permutations
from math import hypot
import sys,csv
sites={
    # Coordinates are approximate centers in 610 × 1000. Reader 494 gave fractions.
    'Claude-494':[(.37,.43),(.60,.54),(.36,.54),(.20,.42),(.74,.58),(.59,.62),(.37,.60),(.19,.47),(.61,.49),(.35,.49)],
    'Claude-495':[(226,429),(365,537),(216,537),(121,425),(447,578),(360,618),(226,602),(116,475),(370,490),(212,485)],
    'Codex-Sol':[(227,428),(367,535),(216,535),(122,423),(447,578),(360,614),(225,600),(117,474),(371,488),(215,485)],
}
labels=['خلق','رزق','امات','احیی','الماس','لعل','زمرد','یاقوت','هوا','ماء']

def save(dir,name,cols,data):
    with (dir/f'{name}.csv').open('w',encoding='utf8',newline='')as f:
        z=csv.writer(f,lineterminator='\n');z.writerow(cols.split());z.writerows(data)
def run(out):
    out.mkdir(parents=True,exist_ok=True)
    points=[];trials=[];pairs=[]
    for reader,s in sites.items():
        if reader.endswith('494'):
            s=[(round(610*x,1),round(1000*y,1))for x,y in s]
        for name,(x,y)in zip(labels,s):points.append([reader,name,x,y])
        for i in range(4):
            a,b=s[i]
            for j in range(4):
                c,d=s[j+4]
                pairs.append([reader,labels[i],labels[j+4],int(i==j),round(c-a,1),round(d-b,1),
                              round(hypot(c-a,d-b),2)])
        for q in permutations(range(4)):
            dx=[round(abs(s[i][0]-s[4+j][0]),1)for i,j in enumerate(q)]
            dy=[round(s[j+4][1]-s[i][1],1)for i,j in enumerate(q)]
            trials.append([reader,' '.join(labels[j+4]for j in q),int(q==tuple(range(4))),
                round(sum(dx),1),round(sum(map(hypot,dx,dy)),2),
                *[sum(x<=k and y>0 for x,y in zip(dx,dy))for k in (10,15,20,30,40)],sum(y<=0 for y in dy)])
        test=trials[-24]
        assert test[2]==1 and test[7]==3
        print(reader,'matched within 20',sum(a[7]==3 for a in trials[-24:]),'of 24',
              'template',test[3:5],'best x',min(a[3]for a in trials[-24:]),'best xy',min(a[4]for a in trials[-24:]))
    save(out,'page105-positions','reader label x y',points)
    save(out,'page105-pairs','reader action stone customary dx dy distance',pairs)
    save(out,'page105-placements','reader stones customary total_horizontal total_distance below10 below15 below20 below30 below40 not_below',trials)

if __name__=='__main__':run(Path(sys.argv[1]))
