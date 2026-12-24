"""Check reverse matching against brute-force forward generation at every toy start."""
import random
from reverse import *


def check():
    rng=random.Random(331)
    t=0;matched=0
    for a in range(24):
        w=[rng.choice(("ا","هم","ن","باب","قلم","ر","نا","انا","في","قول","الفرح","با","ي","و","العمل","رغم","ت"))for _ in range(93)]
        v=[sum(ab[c]for c in z)for z in w]
        v[27]=0
        for m,nums,stream in compile_streams(w,v,RULES):
            known=defaultdict(list)
            for i in range(len(nums)):
                p,stop,why=apply(nums,i,N,m)
                if complete(why) and p and tuple(sorted(set(p)))==p:
                    known[p].append((i+1,stop-i))
            for p,expected in known.items():
                got=[(r["start"],r["consumed"])for r in
                    occurrence("toy","toy",w,[len(w)],m,stream,nums,"check",p,wanted(p,m))if r["natural"]]
                assert got==expected,(m,p,got,expected)
                t+=1;matched+=len(got)
    print(t,"masks reproduce",matched,"toy hits with their stopping points")
    for m in RULES:
        p=(*range(2,8),*range(11,18),*range(24,31),*range(41,51))
        units=list(wanted(p,m))
        if m in RUN:units=[2]+units
        s=bytecode(m,units)
        w=["ا"]*len(units)
        z=list(occurrence("toy","toy",w,[len(w)],m,s,units,"test",p,wanted(p,m)))
        assert len(z)==1 and z[0]["start"]==1 and z[0]["natural"]==1,m
    print("All ten planted tests passed")


if __name__=="__main__":check()
