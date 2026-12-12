// Build null maxima from a compact normalized word dictionary and paragraph ids.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
struct Word { vector<int> chars; int first,last,uniform,alternating; };
using Score=array<int,4>;
int readint(){
    int n;
    if(fread(&n,4,1,stdin)!=1) return -1;
    return n;
}
void update(Score &best, const vector<Word> &dict, const vector<int> &words){
    int last=-1, run=0, each=0, strict=0, prev=-1;
    static vector<int> chars, boundary;
    chars.clear(); boundary.clear();
    for(int id:words){
        const auto &w=dict[id];
        const int n=w.chars.size();
        if(w.uniform){
            run=(prev==1-w.first?run:0)+n;
            prev=w.first;
            if(run>n)best[0]=max(best[0],run);
        } else {prev=-1;run=0;}
        if(w.alternating){
            each+=n;
            strict=(last==1-w.first?strict:0)+n;
            last=w.last;
            if(each>n)best[1]=max(best[1],each);
            if(strict>n)best[2]=max(best[2],strict);
        } else {last=-1;each=strict=0;}
        boundary.push_back(chars.size());
        chars.insert(chars.end(),w.chars.begin(),w.chars.end());
    }
    // A palindrome must include the first letter of the first word
    // and the last letter of a later word. Expand from the centre,
    // checking boundaries only on a match as long as the current best.
    int N=chars.size();
    if(N<=best[3] || N<7)return;
    boundary.push_back(N);
    for(int centre=0;centre<N;centre++)for(int e=0;e<=1;e++){
        int x=centre,y=centre+e;
        if(!e){x--;y++;}
        while(x>=0 && y<N && chars[x]==chars[y]){
            if(y-x+1>best[3] && y-x+1>=7){
                auto it=lower_bound(boundary.begin(),boundary.end(),x);
                if(it!=boundary.end() && *it==x && it+1<boundary.end() && *(it+1)<y+1 &&
                    binary_search(it+2,boundary.end(),y+1)){
                    int kinds=0, seen[4]={};
                    for(int j=x;j<=y && kinds<4;j++){
                        if(find(seen,seen+kinds,chars[j])==seen+kinds)seen[kinds++]=chars[j];
                    }
                    if(kinds>=4)best[3]=y-x+1;
                }
            }
            --x;++y;
        }
    }
}
int main(){
    static_assert(sizeof(int)==4);
    int d=readint();
    vector<Word> dict(d);
    for(auto &w:dict){
        w.first=readint(); w.last=readint(); w.uniform=readint(); w.alternating=readint();
        w.chars.resize(readint());
        for(auto &c:w.chars)c=readint();
    }
    mt19937 gen(193611);
    Score results[2][199]={};
    for(int a;(a=readint())>=0;){
        vector<int> w(readint());
        for(auto &v:w)v=readint();
        update(results[a][0],dict,w);
        for(int size:{1,2}){
            vector<int> ix((w.size()+size-1)/size), copy;
            copy.reserve(w.size());
            for(int rep=1;rep<=99;rep++){
                iota(ix.begin(),ix.end(),0);
                // Rejection sampling rather than implementation-dependent std::shuffle
                for(int n=ix.size();n>1;--n){
                    uint32_t r;
                    do {r=gen();}while(r<(-uint32_t(n))%n);
                    swap(ix[n-1],ix[r%n]);
                }
                copy.clear();
                for(int j:ix){
                    copy.push_back(w[j*size]);
                    if(size==2 && (j*2+1)<int(w.size()))copy.push_back(w[j*size+1]);
                }
                update(results[a][(size-1)*99+rep],dict,copy);
            }
        }
    }
    for(auto &corpus:results)for(auto &s:corpus)printf("%d %d %d %d\n",s[0],s[1],s[2],s[3]);
}
