// Highest local score across all unordered pairs of lists in one permutation.
// c++ -O3 -std=c++17 page_null.cpp -o /tmp/page-null
#include <cstdint>
#include <iostream>
#include <vector>
#include <algorithm>
#include <cassert>
using namespace std;

int main(){
    int draws, n;
    if(!(cin>>draws>>n) || draws<=0 || n<=1) return 2;
    vector<int> m(n);
    for (int& i:m) cin>>i;
    int M=*max_element(m.begin(),m.end());
    assert(M>0 && M<=8000);
    vector<vector<int>> x(n);
    for(int b=0;b<n;b++)x[b].resize(m[b]);
    using S=int16_t;
    vector<S> tmp(2*(M+1));
    int levels;
    cin>>levels;
    vector<vector<S>> scores(levels,vector<S>(levels));
    for(auto& row:scores)for(S& value:row)cin>>value;
    vector<vector<S>> line(levels,vector<S>(M));
    for(int t=0;t<draws;t++){
        for(auto& y:x)for(int& z:y)if(!(cin>>z) || z<0 || z>=levels)return 3;
        S best=0;
        for(int right=1;right<n;right++){
            const int w=m[right];
            for(int v=0;v<levels;v++)
                for(int j=0;j<w;j++)line[v][j]=scores[v][x[right][j]];
            for(int left=0;left<right;left++){
                if(min(w,m[left])*2<=best)continue;
                S* old=tmp.data();
                S* next=old+M+1;
                fill(old,old+w+1,0);
                next[0]=0;
                for(int z:x[left]){
                    const S* p=line[z].data();
                    S high=0;
                    for(int j=0;j<w;j++){
                        S a=old[j]+p[j];
                        next[j+1]=max(S(0),a);
                        high=max(high,a);
                    }
                    best=max(best,high);
                    swap(old,next);
                }
            }
        }
        cout<<best<<'\n';
    }
}
