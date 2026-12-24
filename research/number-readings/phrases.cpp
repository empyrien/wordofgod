// Apply six fixed 19-step paths and identical trial orders to each eligible target.
#include "order.hpp"
#include <unordered_map>
#include <utility>
using namespace reading;
namespace {
constexpr int N=19, NEG=-1000000;
using Route=array<int,N>;
struct Winner{int value=NEG;string id;};
bool better(const Winner& a,const Winner& b){
    return a.value>b.value||(a.value==b.value && a.id<b.id);
}
struct Trial {
    string kind;
    int trial=0;
    Route path{};
    array<int,N-1> edge{};
    array<Winner,3> best{};
    void add(int val,const string& id) {
        if(val<best.back().value)return;
        Winner q{val,id};
        for(auto& w:best)if(better(q,w))swap(q,w);
    }
};
struct Method {
    string name;
    vector<Trial> trials;
    vector<pair<int,int>> indices;
    vector<int> values;
    int count=0;
    Book first;
    const Route& path()const{return trials[0].path;}
    void index(){
        unordered_map<uint64_t,int> slots;
        for(auto& t:trials) {
            check(t.path.back()==path().back(),"inconsistent room");
            for(int j=0;j<N-1;j++) {
                int x=t.path[j],y=t.path[j+1];
                check(x>=1&&y>x,"unordered path");
                auto k=key(x,y);
                auto r=slots.emplace(k,int(indices.size()));
                if(r.second)indices.emplace_back(x-1,y-1);
                t.edge[j]=r.first->second;
            }
        }
        values.resize(indices.size());
    }
    void run(const Book& b,const Language& L) {
        if(b.size()<path().back())return;
        if(count==0||b.pin<first.pin)first=b;
        count++;
        for(size_t i=0;i<indices.size();i++){
            auto [x,y]=indices[i];
            values[i]=L.edge(b.words[x],b.words[y]);
        }
        for(auto& t:trials) {
            int s=score(N-1,[&](int j){return values[t.edge[j]];});
            t.add(s,b.pin);
        }
    }
};
}
int main(int argc,char** argv){
    check(argc==3,"phrases raw local");
    Language L(argv[1]);
    string d=string(argv[2])+"/";
    ifstream f(d+"paths.tsv");
    vector<Method> methods;
    string id;
    while(f>>id) {
        if(methods.empty()||methods.back().name!=id) {
            methods.emplace_back();
            methods.back().name=id;
        }
        Trial t;
        f>>t.kind>>t.trial;
        for(int& q:t.path)f>>q;
        check(bool(f),"invalid route");
        methods.back().trials.push_back(t);
    }
    check(methods.size()==6 && f.eof(),"method count");
    for(auto& m:methods) {
        check(m.trials.size()==2998 && m.trials[0].kind=="real"&&m.trials[1].kind=="singles","orders");
        m.index();
    }
    int n=0;
    eachbook(argv[1],[&](Book& b){
        if(b.pin.substr(0,2)!="BH"||b.pin!=b.family)return;
        n++;
        if(b.pin=="BH00001"){
            check(b.ends.at(0)==8&&b.size()==10315,"Aqdas");
            b.words.erase(b.words.begin(),b.words.begin()+8);
        }
        for(auto& m:methods)m.run(b,L);
    });
    check(n==11417,"target count");
    ofstream table(d+"leaders.csv"),top(d+"best3.csv");
    table<<"name,kind,trial,size,target,score\n";
    top<<"name,kind,rank,target,score\n";
    for(auto& m:methods) {
        check(m.count>=3,"too few targets");
        for(auto& t:m.trials) {
            auto a=t.best[0];
            table<<m.name<<','<<t.kind<<','<<t.trial<<','<<m.count<<','<<a.id<<','<<a.value<<'\n';
        }
        for(int i:{0,1}) {
            auto& t=m.trials[i];int j=0;
            for(auto a:t.best)top<<m.name<<','<<t.kind<<','<<++j<<','<<a.id<<','<<a.value<<'\n';
        }
        cout<<m.name<<" targets "<<m.count<<" unique edges "<<m.indices.size()<<endl;
    }
    ifstream src(d+"controls.tsv");
    ofstream ref(d+"prose.csv"),insert(d+"insertions.csv");
    ref<<"text,lang,start,score\n";
    insert<<"name,item,text,target,score,runner,strict";
    for(auto& m:methods)insert<<','<<m.name;
    insert<<'\n';
    int r=0,start;
    string lang;
    while(src>>id>>lang>>start){
        array<int,38> text{};
        for(int& w:text)src>>w;
        check(bool(src),"missing insertion");
        int s=score(N-1,[&](int j){return L.edge(text[j],text[j+1]);});
        ref<<id<<','<<lang<<','<<start<<','<<s<<'\n';
        if(++r>20)continue;
        for(auto& m:methods){
            auto w=m.first.words;
            for(int i=0;i<N;i++)w[m.path()[i]-1]=text[i];
            int runner=NEG;
            vector<int> test;
            for(auto& x:methods){
                for(auto& a:x.trials[0].best)if(a.id!=m.first.pin)runner=max(runner,a.value);
                int v=x.path().back()>int(w.size())?NEG:score(N-1,[&](int j){
                    return L.edge(w[x.path()[j]-1],w[x.path()[j+1]-1]);
                });
                test.push_back(v);
                if(x.name!=m.name)runner=max(runner,v);
                else check(v==s,"bad insertion");
            }
            insert<<m.name<<','<<r<<','<<id<<','<<m.first.pin<<','<<s<<','<<runner<<','<<(s>runner);
            for(int v:test)insert<<','<<v;
            insert<<'\n';
        }
    }
    check(r==2160&&src.eof()&&ref&&insert&&table&&top,"I/O error");
}
