// For each source end, compute minimum changes against every eligible suffix.
// Conventional dynamic programming. A zero resets the matrix at a hard boundary.
#include <algorithm>
#include <array>
#include <atomic>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
using namespace std;

using Vec=vector<int>;
struct Record {string pin; Vec v;};
struct Best {
    int cost=1000,id=-1,end=0;
    long long count=0;
    void offer(int d,int book,int last){
        if(d<cost){cost=d;id=book;end=last;count=1;}
        else if(d==cost)count++;
    }
};
struct Pattern {string name;Vec v;Best same,any;};

void evaluate(Pattern &p,const vector<Record>& db){
    const int m=int(p.v.size());
    if(m<1||m>52)throw runtime_error("invalid length");
    array<int,53> prev{},cur{};
    for(int k=0;k<int(db.size());k++){
        const Vec& v=db[k].v;
        cur[0]=0;
        int start=0;
        for(int j=0;j<=m;j++)prev[j]=j;
        for(int i=0;i<int(v.size());i++){
            const int value=v[i];
            if(value<=0){
                start=i+1;
                for(int j=0;j<=m;j++)prev[j]=j;
                continue;
            }
            if(i-start+1>=m){
                int gap=0;
                for(int j=0;j<m;j++)gap+=v[i+1-m+j]!=p.v[j];
                p.same.offer(gap,k,i+1);
            }
            // Only a free prefix of the source is permitted.
            for(int j=1;j<=m;j++)
                cur[j]=min(prev[j-1]+int(value!=p.v[j-1]),min(cur[j-1],prev[j])+1);
            p.any.offer(cur[m],k,i+1);
            for(int j=1;j<=m;j++)prev[j]=cur[j];
        }
    }
}

int main(int argc,char** argv){
    if(argc!=5)return 2;
    ifstream src(argv[1]),pat(argv[2]);
    ofstream output(argv[3]);
    int t=stoi(argv[4]);
    if(!src||!pat||!output||t<1||t>12)throw runtime_error("files or worker count");
    vector<Record>db;
    vector<Pattern>patterns;
    auto read=[](auto& stream,auto& store){
        string s;
        while(getline(stream,s)){
            istringstream line(s);
            string id; int x;
            if(!(line>>id))throw runtime_error("record");
            store.emplace_back();
            auto& r=store.back();
            if constexpr(is_same_v<decltype(store), vector<Record>&>) r.pin=id;
            else r.name=id;
            while(line>>x)r.v.push_back(x);
            if(!line.eof())throw runtime_error("trailing field");
        }
    };
    read(src,db);read(pat,patterns);
    if(!is_sorted(db.begin(),db.end(),[](auto&a,auto&b){return a.pin<b.pin;}))throw runtime_error("order");
    atomic<int> next{0};
    auto work=[&](){
        for(;;){
            int i=next++;
            if(i>=int(patterns.size()))break;
            evaluate(patterns[i],db);
        }
    };
    vector<thread> workers;
    for(int i=0;i<t;i++)workers.emplace_back(work);
    for(auto& w:workers)w.join();
    output<<"label,method,minimum,tied_ends,source,end\n";
    for(auto& p:patterns)for(string method:{"equal","any"}){
        Best b=method=="equal"?p.same:p.any;
        if(b.id<0)throw runtime_error("no eligible string");
        output<<p.name<<','<<method<<','<<b.cost<<','<<b.count<<','<<db[b.id].pin<<','<<b.end<<'\n';
    }
    if(!output.good())throw runtime_error("output");
}
