// UTF-8 input is handled by search.py. Here each symbol has a positive integer ID.
// A missing cell (zero) always breaks the candidate.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
const int K=19;
using Hit=array<int,3>; // zero based offset, width, kind
using V=vector<int>;

static bool rows(const V &a,int i,int k,const V &rank,bool latin){
    const int count=latin?k:(k==3?6:24);
    if(i+count*k>int(a.size()))return false;
    // Second row must start with a known symbol.
    int key=rank[a[i+k]];
    if(key<0 || key>=k || (latin && key==0)) return false;
    int cols[K]={};
    int forms[24];
    for(int row=0;row<count;row++){
        int seen=0,code=0;
        for(int col=0;col<k;col++){
            int r=rank[a[i+k*row+col]];
            if(r<0 || r>=k || (seen&(1<<r)))return false;
            seen|=1<<r;
            if(latin){
                if(cols[col]&(1<<r))return false;
                cols[col]|=1<<r;
            }else code=code*k+r;
        }
        if(!latin){
            if(find(forms,forms+row,code)!=forms+row)return false;
            forms[row]=code;
        }
    }
    return true;
}

static vector<Hit> search(const V &a){
    const int n=int(a.size());
    vector<Hit> out;
    if(n<13)return out;
    V rank(*max_element(a.begin(),a.end())+1,-1);
    int last[K][K]={};
    for(int i=0;i<=n-13;i++){
        int k=0;
        while(k<K && i+k<n && a[i+k] && rank[a[i+k]]==-1){
            rank[a[i+k]]=k;
            k++;
        }
        for(int m=3;m<=min(k,4);m++)
            if(rows(a,i,m,rank,false))out.push_back({i,m,0});
        for(int m=4;m<=k && i+m*m<=n;m++)
            if(rows(a,i,m,rank,true))out.push_back({i,m,1});
        for(int m=0;m<k;m++)rank[a[i+m]]=-1;
        for(int step=1;step<=2;step++){
            if(i+11*step+1>=n)continue;
            const int key=i*2+step;
            int used[K],distinct=0;
            bool self=false;
            for(int j=i,c=1;j+1<n && c<=K*K;j+=step,c++){
                int x=a[j],y=a[j+1];
                if(!x||!y)break;
                if(rank[x]<0){
                    if(distinct==K)break;
                    rank[x]=distinct;used[distinct++]=x;
                }
                if(rank[y]<0){
                    if(distinct==K)break;
                    rank[y]=distinct;used[distinct++]=y;
                }
                int &stamp=last[rank[x]][rank[y]];
                if(stamp==key)break;
                stamp=key;
                self|=x==y;
                if(distinct>=4 && c==distinct*(distinct-1+int(self)))
                    out.push_back({i,distinct,2*step+int(self)});
            }
            for(int m=0;m<distinct;m++)rank[used[m]]=-1;
        }
    }
    return out;
}

int main(){
    ios_base::sync_with_stdio(false);
    int n;
    while(cin.read(reinterpret_cast<char*>(&n),sizeof(int))){
        if(n<0 || n>5000000)return 1;
        V a(n);
        if(!cin.read(reinterpret_cast<char*>(a.data()),sizeof(int)*n))return 2;
        auto hits=search(a);
        int count=hits.size();
        cout.write(reinterpret_cast<char*>(&count),sizeof(int));
        for(auto &h:hits)cout.write(reinterpret_cast<const char*>(h.data()),3*sizeof(int));
    }
    return 0;
}
