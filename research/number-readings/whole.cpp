// Search all starting windows into one long destination. Whole-book test.
// No selected word forms enter this program. See whole-plan.md.
#include "source_variant.hpp"
#include <thread>
#include <atomic>
#include <map>
#include <numeric>
#include <chrono>
using namespace reading;

constexpr int K=38, M=10307;
using Window=array<int,K>;
struct Trial{string tag;int index;Window perm;};
struct Choice{
    int score=-10000000,src=-1,start=-1,last=-1;
    bool beats(const Choice& q)const{
        if(score!=q.score)return score>q.score;
        if(src!=q.src)return src<q.src;
        return start<q.start;
    }
};
struct Source{
    string pin,fam;
    int group;
    vector<int> vals,eligible;
};
struct Held {string id,language;int pos;Window words;};
struct Result {vector<Choice> top,books;};

// Additional control for the later experiment in reduced-plan.md.
inline void retain_ones(const int* v,const Window& perm,Window& result){
    int j=0;
    for(int i=0;i<K;i++){
        if(v[i]==1)result[i]=i;
        else{
            while(v[perm[j]]==1)++j;
            result[i]=perm[j++];
        }
    }
}

struct Links {
    vector<int> local;
    vector<int16_t> values;
    int width;
    Links(const Language& lang,const vector<int>& bank,const vector<Held>& examples):
        local(lang.dict.size(),-1){
        vector<int> ids;
        auto insert=[&](int w){
            if(local[w]<0){local[w]=ids.size();ids.push_back(w);}
        };
        for(int w:bank)insert(w);
        for(int j=0;j<20;j++)for(int w:examples[j].words)insert(w);
        width=ids.size();
        values.resize(width*width);
        for(int i=0;i<width;i++)for(int j=0;j<width;j++)
            values[i*width+j]=int16_t(lang.edge(ids[i],ids[j]));
    }
    vector<int> localize(const vector<int>& bank)const{
        vector<int> result;
        for(int w:bank){check(w>0&&local[w]>=0,"unindexed word");result.push_back(local[w]);}
        return result;
    }
    int evaluate(const vector<int>& dst,const int* v,const Window& p)const{
        int cursor=v[p[0]]-1,previous=dst[cursor];
        return score(K-1,[&](int j){
            cursor+=v[p[j+1]];
            int next=dst[cursor];
            int q=values[previous*width+next];
            previous=next;
            return q;
        });
    }
};

Result scan(const vector<Source>& input,int groups,const Links& links,const vector<int>& dst,const Trial& trial){
    bool detail=trial.tag=="real",preserve=trial.tag=="keep";
    vector<Choice> best(groups);
    Result out;
    for(int m=0;m<int(input.size());m++){
        auto& b=input[m];
        Choice win;
        for(int i:b.eligible){
            Window kept;
            if(preserve)retain_ones(b.vals.data()+i,trial.perm,kept);
            int q=links.evaluate(dst,b.vals.data()+i,preserve?kept:trial.perm);
            if(q>win.score){
                win.score=q;win.src=m;win.start=i;
            }
        }
        if(win.src==-1)continue;
        win.last=accumulate(b.vals.begin()+win.start,b.vals.begin()+win.start+K,0);
        if(win.beats(best[b.group]))best[b.group]=win;
        if(detail)out.books.push_back(win);
    }
    partial_sort(best.begin(),best.begin()+8,best.end(),[](auto& x,auto& y){return x.beats(y);});
    out.top.assign(best.begin(),best.begin()+8);
    return out;
}

int main(int argc,char** argv){
    check(argc>=4&&argc<=6,"whole CACHE OUTPUT_DIRECTORY THREADS [REDUCED_VALUES [REPLACEMENTS]]");
    bool reduced=argc>=5;
    const auto changes=overrides(argc==6?argv[5]:nullptr);
    const string root=argv[1],dir=argv[2];
    int threads=stoi(argv[3]);
    check(threads>=1&&threads<=16,"threads");
    Language lang(root);
    if(reduced){
        ifstream choices(argv[4]);
        int j,x,index=0;
        while(choices>>j>>x){
            check(j==++index && j<int(lang.dict.size()),"bad index");
            check((x>0)==(lang.dict[j].value>0),"unexpected reduced count");
            lang.dict[j].value=x;
        }
        check(index+1==int(lang.dict.size()),"missing count");
    }
    vector<Trial> trials;
    vector<Held> examples;
    ifstream orders(dir+"/orders.tsv"),ctrl(dir+"/controls.tsv");
    Trial t;
    while(orders>>t.tag>>t.index){
        for(int& x:t.perm)orders>>x;
        auto p=t.perm;
        sort(p.begin(),p.end());
        for(int i=0;i<K;i++)check(p[i]==i,"order");
        trials.push_back(t);
    }
    Held h;
    while(ctrl>>h.id>>h.language>>h.pos){
        for(auto& i:h.words)ctrl>>i;
        examples.push_back(h);
    }
    check(trials.size()==(reduced?598U:399U)&&examples.size()==2160,"input counts");
    vector<int> bank;
    vector<Source> sources;
    map<string,int> group;
    int total=0;
    eachbook(root,[&](Book& b){
        if(b.pin=="BH00001"){
            check(b.ends.size()==191&&b.ends[0]==8,"target boundary");
            bank.assign(b.words.begin()+8,b.words.end());
        }
        if(b.family=="BH00001"||b.pin.substr(0,2)=="AB")return;
        Source a;
        a.pin=b.pin;a.fam=b.family;
        a.group=group.emplace(a.fam,int(group.size())).first->second;
        int sum=0,bad=0;
        auto it=changes.find(b.pin);
        int size=it==changes.end()?b.size():int(it->second.size());
        for(int i=0;i<size;i++){
            int x=it==changes.end()?lang.dict[b.words[i]].value:it->second[i];
            a.vals.push_back(x);
            sum+=x;bad+=x<=0;
            if(i>=K){sum-=a.vals[i-K];bad-=a.vals[i-K]<=0;}
            if(i>=K-1 && !bad && sum<=M)a.eligible.push_back(i-K+1);
        }
        total+=a.eligible.size();
        sources.push_back(std::move(a));
    });
    check(int(bank.size())==M && sources.size()==12311 && (reduced?total>5000000:total==2990560),"eligible addresses");
    sort(sources.begin(),sources.end(),[](auto& a,auto& b){return a.pin<b.pin;});
    cout<<total<<" complete instruction windows from "<<sources.size()<<" books"<<endl;
    Links links(lang,bank,examples);
    auto dest=links.localize(bank);
    cout<<"Numeric scoring matrix "<<links.width<<" squared."<<endl;
    vector<Result> results(trials.size()+20);
    atomic<int> j{0},finished{0};
    auto start=chrono::steady_clock::now();
    int first=0;
    while(sources[first].eligible.empty())first++;
    int w0=sources[first].eligible[0];
    auto& s0=sources[first];
    auto work=[&]{
        for(;;){
            int r=j.fetch_add(1);
            if(r>=int(results.size()))return;
            if(r<int(trials.size())){
                results[r]=scan(sources,group.size(),links,dest,trials[r]);
            }else{
                vector<int> copy=dest;
                int pos=-1;
                for(int i=0;i<K;i++){
                    pos+=s0.vals[w0+i];
                    copy.at(pos)=links.local[examples[r-trials.size()].words[i]];
                }
                results[r]=scan(sources,group.size(),links,copy,trials[0]);
            }
            int done=++finished;
            if(done%25==0||done==int(results.size())||done==1)cout<<"Runs "<<done<<" / "<<results.size()<<" at "
                    <<chrono::duration_cast<chrono::seconds>(chrono::steady_clock::now()-start).count()<<" s"<<endl;
        }
    };
    vector<thread> workers;
    for(int i=0;i<threads;i++)workers.emplace_back(work);
    for(auto& x:workers)x.join();
    ofstream leaders(dir+"/leaders.csv"),perbook(dir+"/books.csv"),plants(dir+"/sensitivity.csv");
    leaders<<"tag,trial,rank,source,family,start,score,last\n";
    for(int r=0;r<int(trials.size());r++)for(int i=0;i<8;i++){
        Choice c=results[r].top[i];auto& s=sources[c.src];
        leaders<<trials[r].tag<<','<<trials[r].index<<','<<i+1<<','<<s.pin<<','<<s.fam<<','
          <<c.start+1<<','<<c.score<<','<<c.last<<'\n';
    }
    perbook<<"source,family,eligible,best_start,score,last\n";
    for(Choice q:results[0].books){
        auto& a=sources[q.src];
        perbook<<a.pin<<','<<a.fam<<','<<a.eligible.size()<<','<<q.start+1<<','<<q.score<<','<<q.last<<'\n';
    }
    plants<<"record,lang,first,score,over_max,over_eighth,designated,start,winner,position,same_steps,won\n";
    for(int i=0;i<int(examples.size());i++){
        auto& ex=examples[i];
        int z=score(K-1,[&](int j){return lang.edge(ex.words[j],ex.words[j+1]);});
        plants<<ex.id<<','<<ex.language<<','<<ex.pos<<','<<z<<','<<(z>results[0].top[0].score)<<','<<(z>results[0].top[7].score)<<',';
        if(i<20){
            auto w=results[i+trials.size()].top[0];
            auto& b=sources[w.src];
            bool same=equal(b.vals.begin()+w.start,b.vals.begin()+w.start+K,s0.vals.begin()+w0);
            check(w.score>=z,"a plant failed to enter the comparison");
            if(same)check(w.score==z,"same addresses, inconsistent score");
            plants<<s0.pin<<','<<w0+1<<','<<b.pin<<','<<w.start+1<<','<<same<<','<<(w.src==first&&w.start==w0);
        }else plants<<",,,,,";
        plants<<'\n';
    }
    check(leaders.good()&&perbook.good()&&plants.good(),"output files");
}
