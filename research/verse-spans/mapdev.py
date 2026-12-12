"""Independent monochapter ordered traces. Keep one exact fragment per source verse."""
from locate import *

def best(w,finder):
    anchors=[h for h in finder.hits(w) if h[0]>=28 and h[6]>=12]
    paths=[]
    def rank(path):
        return len(path),sum(min(25,h[6]) for h in path),-(path[-1][3]-path[0][3]),-path[0][0]
    for h in anchors:
        start,end,s,v,*_=h
        choices=[p for p in paths if p[-1][1]<=start and p[-1][2]==s and 0<v-p[-1][3]<=45]
        paths.append(max(choices,key=rank,default=[])+[h])
    return max(paths,key=rank,default=[])


def report(n,p,w,path):
    return dict(chapter=n,tokens=len(w),first=p[0],last=p[-1],
                surah=path[0][2] if path else None,
                ordered=[dict(verse=v,word=a+1,end=b,paragraph=p[a],src=j+1,stop=k,width=m)
                         for a,b,s,v,j,k,m in path])


if __name__=='__main__':
    folder=Path(sys.argv[1])
    find=Finder(quran(sys.argv[2]))
    for n,w,p in qa(folder):
        if n>65:break
        path=best(w,find)
        if len(path)>=3:print(n,path[0][2],','.join(str(r[3]) for r in path),path[0][0],path[-1][0])
