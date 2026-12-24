// Exact transfer of the 38-instruction search. No words, excerpts or labels in the ranker.
#include "source_variant.hpp"
#include <numeric>
#include <atomic>
#include <chrono>
#include <thread>
#include <map>
#include <tuple>
using namespace reading;
constexpr int K=38;
using W38=array<int,K>;
struct Trial{string kind;int id; W38 order;};
struct Input{string source,family;vector<int> steps;};
struct Offset{int src,pos,limit;};
struct Held{string id;int first;W38 words;};
struct Winner{
    int score=-10000000,src=-1,pos=-1;
    long long tied=0;
    void add(int n,int i,int j){
        if(n>score){score=n;src=i;pos=j;tied=1;}
        else if(n==score)++tied; // in sorted source order
    }
};
struct Result{Winner best,bb,bh;};

struct JoinScores{
    vector<int> word;
    vector<int16_t> edge;
    int width;
    JoinScores(const Language& model,const Book& b,const Held& ex,int threads):word(model.dict.size(),-1){
        vector<int> ids;
        auto include=[&](int w){if(word[w]<0){word[w]=int(ids.size());ids.push_back(w);}};
        for(int x:b.words)include(x);
        for(int x:ex.words)include(x);
        width=int(ids.size());
        edge.resize(size_t(width)*width);
        atomic<int> index{0};
        auto run=[&]{
            for(;;){
                int i=index.fetch_add(1);
                if(i>=width)return;
                for(int j=0;j<width;j++)edge[size_t(i)*width+j]=int16_t(model.edge(ids[i],ids[j]));
            }
        };
        vector<thread> workers;
        for(int i=0;i<threads;i++)workers.emplace_back(run);
        for(auto& t:workers)t.join();
    }
    inline int total(const vector<int>& target,const int* src,const W38& order)const{
        int pos=src[order[0]]-1;
        int a=target[pos];
        return score(K-1,[&](int i){
            pos+=src[order[i+1]];
            int b=target[pos];
            int v=edge[size_t(a)*width+b];
            a=b;
            return v;
        });
    }
};

int main(int argc,char**argv){
    check(argc==4||argc==5,"transfer RAW TRANSFER_WORK THREADS [REPLACEMENTS]");
    const auto changes=overrides(argc==5?argv[4]:nullptr);
    const string root=argv[1],dir=argv[2];
    int n=stoi(argv[3]);
    check(n>=1&&n<=12,"thread count");
    Language model(root);
    vector<Trial> trials;
    vector<Held> controls;
    ifstream ord(dir+"/orders.tsv"),ctrl(dir+"/controls.tsv"),pick(dir+"/which.tsv");
    Trial r;
    while(ord>>r.kind>>r.id){
        for(int& x:r.order)ord>>x;
        auto z=r.order;sort(z.begin(),z.end());
        for(int j=0;j<K;j++)check(z[j]==j,"malformed permutation");
        trials.push_back(r);
    }
    Held e;
    string lang;
    while(ctrl>>e.id>>lang>>e.first){
        for(int& x:e.words)ctrl>>x;
        controls.push_back(e);
    }
    map<string,int> desired;
    string key;int index;
    while(pick>>key>>index)desired.emplace(key,index);
    check(controls.size()==2160&&trials.size()==399&&desired.size()==11416,"unexpected inputs");
    vector<Book> targets;
    vector<Input> sources;
    eachbook(root,[&](const Book& b){
        if(b.pin.substr(0,2)=="AB")return;
        if(b.pin.substr(0,2)=="BH"&&b.pin==b.family&&b.pin!="BH00001")
            targets.push_back(b);
        Input s;s.source=b.pin;s.family=b.family;
        auto it=changes.find(b.pin);
        if(it!=changes.end())s.steps=it->second;
        else for(int id:b.words)s.steps.push_back(model.dict.at(id).value);
        sources.push_back(std::move(s));
    });
    check(targets.size()==11416&&sources.size()==12312,"record count");
    sort(targets.begin(),targets.end(),[](auto&a,auto&b){
        return make_tuple(a.size(),a.pin)<make_tuple(b.size(),b.pin);
    });
    sort(sources.begin(),sources.end(),[](auto&a,auto&b){return a.source<b.source;});
    vector<vector<Offset>> by_length(targets.back().size()+1);
    for(int j=0;j<int(sources.size());j++){
        auto& v=sources[j].steps;
        int tot=0,bad=0;
        for(int i=0;i<int(v.size());i++){
            tot+=v[i];bad+=v[i]<=0;
            if(i>=K){tot-=v[i-K];bad-=v[i-K]<=0;}
            if(i+1>=K&&!bad&&tot<int(by_length.size()))
                by_length[tot].push_back({j,i-K+1,tot});
        }
    }
    ofstream leaders(dir+"/by-target.csv"),sizes(dir+"/extent.csv"),plants(dir+"/planted.csv");
    leaders<<"target,trial,order,source,start,total,score,tied\n";
    sizes<<"target,language,words,bb,bh,bb_source,bb_start,bb_score,bb_tied,bh_source,bh_start,bh_score,bh_tied\n";
    plants<<"target,source,start,control,control_start,control_score,local_winner,local_start,local_score,tied,same_steps\n";
    vector<Offset> active;
    int limit=0,count=0;
    long long bbc=0,bhc=0;
    const auto start=chrono::steady_clock::now();
    const int last=int(trials.size());
    for(const auto& b:targets){
        size_t previous_size=active.size();
        while(limit<b.size()){
            const auto& more=by_length[++limit];
            active.insert(active.end(),more.begin(),more.end());
        }
        if(previous_size!=active.size()){
            auto less=[](const Offset&a,const Offset&b){return tie(a.src,a.pos)<tie(b.src,b.pos);};
            auto p=active.begin()+previous_size;
            sort(p,active.end(),less);
            inplace_merge(active.begin(),p,active.end(),less);
        }
        if(active.empty())continue;
        vector<Offset> allowed;
        allowed.reserve(active.size());
        int bb=0;
        for(const auto& o:active){
            if(sources[o.src].family==b.pin)continue;
            allowed.push_back(o);
            if(sources[o.src].source[1]=='B')bb++;
        }
        int bh=int(allowed.size())-bb;
        if(allowed.empty())continue;
        bbc+=bb;bhc+=bh;++count;
        const Held& ex=controls.at(desired.at(b.pin));
        const auto& anchor=allowed[0];
        const auto& source=sources[anchor.src];
        JoinScores links(model,b,ex,n);
        vector<int> dest;
        for(int id:b.words)dest.push_back(links.word[id]);
        vector<int> planted=dest;
        int pos=-1;
        for(int j=0;j<K;j++){
            pos+=source.steps[anchor.pos+j];
            planted.at(pos)=links.word[ex.words[j]];
        }
        int check_score=score(K-1,[&](int j){return model.edge(ex.words[j],ex.words[j+1]);});
        check(links.total(planted,&source.steps[anchor.pos],trials[0].order)==check_score,"insertion score");
        vector<Result> results(last+1);
        atomic<int> ix{0};
        auto run=[&]{
            for(;;){
                const int m=ix++;
                if(m>last)return;
                const auto& perm=trials[m==last?0:m].order;
                const auto& dst=m==last?planted:dest;
                Result a;
                for(const auto& w:allowed){
                    const auto& s=sources[w.src];
                    int v=links.total(dst,&s.steps[w.pos],perm);
                    a.best.add(v,w.src,w.pos);
                    if(m==0)(s.source[1]=='B'?a.bb:a.bh).add(v,w.src,w.pos);
                }
                results[m]=a;
            }
        };
        vector<thread> workers;
        for(int i=0;i<n;i++)workers.emplace_back(run);
        for(auto& t:workers)t.join();
        for(int j=0;j<last;j++){
            const auto& win=results[j].best;
            const auto& src=sources[win.src];
            int sum=accumulate(src.steps.begin()+win.pos,src.steps.begin()+win.pos+K,0);
            leaders<<b.pin<<','<<trials[j].kind<<','<<trials[j].id<<','<<src.source<<','
                   <<win.pos+1<<','<<sum<<','<<win.score<<','<<win.tied<<'\n';
        }
        sizes<<b.pin<<','<<b.lang<<','<<b.size()<<','<<bb<<','<<bh;
        for(auto &o:{results[0].bb,results[0].bh}){
            if(o.src<0)sizes<<",,,,";
            else sizes<<','<<sources[o.src].source<<','<<o.pos+1<<','<<o.score<<','<<o.tied;
        }
        sizes<<'\n';
        const auto& winner=results[last].best;
        check(winner.score>=check_score,"missing control");
        bool same=equal(source.steps.begin()+anchor.pos,source.steps.begin()+anchor.pos+K,
                        sources[winner.src].steps.begin()+winner.pos);
        if(same)check(winner.score==check_score,"identical path");
        plants<<b.pin<<','<<source.source<<','<<anchor.pos+1<<','<<ex.id<<','<<ex.first<<','<<check_score<<','
              <<sources[winner.src].source<<','<<winner.pos+1<<','<<winner.score<<','<<winner.tied<<','<<same<<'\n';
        if(count%25==0||allowed.size()>=1000000)cout<<count<<" targets, "<<bbc+bhc<<" windows, "
            <<chrono::duration_cast<chrono::seconds>(chrono::steady_clock::now()-start).count()<<" s"<<endl;
    }
    long long expectedBB=22192230,expectedBH=40485272;
    int expectedCount=416;
    if(!changes.empty()){
        ifstream expected(dir+"/expected.tsv");
        check(bool(expected>>expectedCount>>expectedBB>>expectedBH),"no expected counts");
    }
    check(count==expectedCount&&bbc==expectedBB&&bhc==expectedBH,"mismatch with independent counts");
    check(leaders.good()&&plants.good()&&sizes.good(),"file error");
    cout<<"Complete "<<count<<' '<<bbc<<' '<<bhc<<endl;
}
