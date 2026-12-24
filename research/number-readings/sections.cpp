// Check all admissible steps directly from source symbols, then rank their outputs.
#include "order.hpp"
#include <map>
#include <tuple>
#include <set>
using namespace reading;
namespace{
constexpr int HI=15,LO=8;
using ID=tuple<string,int,int>;
struct Route {
    int id,section,start,valid,n;
    string source;
    array<int,HI> steps{};
};
using Path=array<int,HI>;
struct Order{string name;int index;array<Path,HI+1> p{};};
struct Best {
    int id=-1,score=-1000000000;
    void take(int q,int k){
        if(q>score){score=q;id=k;}
    }
};
}
int main(int argc,char**argv){
    check(argc==3,"sections raw scratch");
    string raw=argv[1],d=string(argv[2])+"/";
    Language L(raw);
    vector<Route> rows;
    map<ID,int> remaining;
    ifstream input(d+"routes.tsv");
    Route a;
    while(input>>a.id>>a.section>>a.source>>a.start>>a.valid>>a.n) {
        check(a.id==int(rows.size())+1&&a.n>=LO&&a.n<=HI,"shape");
        for(int i=0;i<a.n;i++)input>>a.steps[i];
        check(bool(input)&&remaining.emplace(ID(a.source,a.start,a.section),rows.size()).second,"duplicate");
        rows.push_back(a);
    }
    check(input.eof()&&!rows.empty(),"no rows");
    vector<Order> orders(1);
    orders.front().name="real";orders.front().index=0;
    ifstream perms(d+"orders.tsv");
    for(string name:{"steps","fixed","words"})for(int j=1;j<1000;j++){
        Order r;r.name=name;r.index=j;
        for(int n=8;n<=HI;n++){
            int t,k;string g;
            perms>>g>>t>>k;
            check(bool(perms)&&n==k&&j==t&&g==name,"trial");
            set<int> u;
            for(int i=0;i<n;i++){
                int s;perms>>s;
                check(s>=0&&s<n&&u.insert(s).second,"order");
                r.p[n][i]=s;
            }
        }
        orders.push_back(r);
    }
    array<vector<int>,191> dst;
    eachbook(raw,[&](const Book& b){
        if(b.pin!="BH00001")return;
        check(b.ends.size()==191&&b.ends.at(0)==8,"sectioning");
        for(int j=1;j<=190;j++)dst[j].assign(b.words.begin()+b.ends[j-1],b.words.begin()+b.ends[j]);
    });
    int all=0;
    eachbook(raw,[&](const Book& b){
        if(b.pin.substr(0,1)!="B"||b.family=="BH00001")return;
        all+=b.size();
        for(int i=0;i+8<=b.size();i++){
            Path steps{};
            int j=0,x=0;
            bool eligible=true;
            for(;j<8;j++){
                int q=L.dict[b.words[i+j]].value;
                if(q<=0||x+q>178){eligible=false;break;}
                steps[j]=q;x+=q;
            }
            if(!eligible)continue;
            for(int s=1;s<=190;s++){
                int room=int(dst[s].size());
                if(room<x)continue;
                int y=x,n=8;
                bool stop=true;
                while(i+n<b.size()&&y<room){
                    int v=L.dict[b.words[i+n]].value;
                    if(v<=0){stop=false;break;}
                    if(y+v>room)break;
                    check(n<HI,"out of bounds");
                    y+=v;steps[n++]=v;
                }
                auto u=remaining.find(ID(b.pin,i+1,s));
                check(u!=remaining.end(),"missing route");
                const auto& h=rows[u->second];
                check(h.n==n&&h.valid==int(stop)&&equal(steps.begin(),steps.begin()+n,h.steps.begin()),"wrong steps");
                remaining.erase(u);
            }
        }
    });
    check(all==6145662&&remaining.empty(),"coverage");
    ofstream scores(d+"actual.csv"),runs(d+"maxima.csv");
    scores<<"id,score\n";runs<<"kind,trial,n,id,score\n";
    vector<vector<int>> edges(191);
    for(int j=1;j<=190;j++){
        auto& v=dst[j];int n=int(v.size());
        if(n<47)continue;
        edges[j].resize(n*n);
        for(int u=0;u<n;u++)for(int l=0;l<n;l++)
            edges[j][u*n+l]=L.edge(v[u],v[l]);
    }
    for(auto& p:orders){
        array<Best,HI+1> best{};
        bool words=p.name=="words",fixed=p.name=="fixed";
        for(const auto& r:rows){
            if(!r.valid)continue;
            int n=r.n,s=r.section;
            const auto& t=p.p[n];
            Path addresses{},local{};
            int x=-1;
            if(words){
                for(int i=0;i<n;i++)local[i]=(x+=r.steps[i]);
                for(int i=0;i<n;i++)addresses[i]=local[t[i]];
            }else if(fixed){
                int b=0;
                for(int i=0;i<n;i++){
                    int v=r.steps[i];
                    if(i&&v!=1){
                        while(b<n&&(!t[b]||r.steps[t[b]]==1))b++;
                        check(b<n,"fixed");
                        v=r.steps[t[b++]];
                    }
                    addresses[i]=(x+=v);
                }
            }else{
                for(int i=0;i<n;i++)addresses[i]=(x+=r.steps[p.index?t[i]:i]);
            }
            int len=int(dst[s].size());
            int val=score(n-1,[&](int j){return edges[s][addresses[j]*len+addresses[j+1]];});
            if(!p.index)scores<<r.id<<','<<val<<'\n';
            best[n].take(val,r.id);
            best[0].take(val,r.id);
        }
        for(int n=0;n<=HI;n++)if(best[n].id!=-1)
            runs<<p.name<<','<<p.index<<','<<n<<','<<best[n].id<<','<<best[n].score<<'\n';
    }
    check(bool(runs)&&bool(scores),"I/O");
    cout<<"Independently checked "<<rows.size()<<" paths in "<<all<<" starts against 190 sections.\n";
}
