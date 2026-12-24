// One entire scan of eight methods and all predeclared comparison orders.
// See opening-plan.md. No text or continuation scores enter selection.
#include "order.hpp"
#include <atomic>
#include <chrono>
#include <cstring>
#include <mutex>
#include <numeric>
#include <thread>
#include <unordered_map>

using namespace reading;
constexpr int L=2*W, METHODS=8, BAD=-10000000;
using Perm=array<int,W>;
using Path24=array<int,L>;

enum Rule {ADDRESS,SUM,SMALL,PARA,EXACT,CLASS,CHOICE,ALIGN};
const string METHODS_NAMES[]={"address","sum","sum19","paragraph","exact","class","choice","parallel"};
const string SLOTS[]={"all","ar","fa","names"};
int cls(int v){return v>0?1+(v-1)%19:0;}

vector<Perm> permutations(const string& root,int limit) {
    vector<Perm> orders;
    ifstream f(root+"/trials.tsv");
    int id;
    while(f>>id) {
        check(id==int(orders.size()),"trial number");
        Perm a{};
        for (auto& j:a)f>>j;
        Perm b=a;
        sort(b.begin(),b.end());
        for(int i=0;i<W;i++)check(b[i]==i,"bad order");
        orders.push_back(a);
        if(int(orders.size())==limit)break;
    }
    check(!orders.empty()&&is_sorted(orders[0].begin(),orders[0].end()),"missing original");
    return orders;
}

// Precompute the number streams once. Incomplete final blocks keep only
// the units that exist. Choice operates on pairs, not individual values.
struct Input {
    Path24 v{},sm{},odd{},even{};
    vector<uint8_t> codes;
    Input(const vector<int>& numbers,const Perm& perm,int maxLen) {
        int n=numbers.size(),i=0;
        codes.reserve(min(maxLen,n));
        bool stop=false;
        for(int st=0;st<n && !stop && st<maxLen;st+=W){
            for(int offset:perm)if(st+offset<n) {
                int b=numbers[st+offset];
                if(b<=0){stop=true;break;}
                if(i<L) {v[i]=b;sm[i]=cls(b);}
                codes.push_back(uint8_t(cls(b)));
                ++i;
            }
        }
        int j=0;
        for(int st=0;st<L && st<n/2;st+=W) {
            for(int offset:perm)if(st+offset<n/2) {
                int x=2*(st+offset);
                if(numbers[x]<=0||numbers[x+1]<=0)return;
                odd[j]=cls(numbers[x]);
                even[j++]=numbers[x+1];
            }
        }
    }
};

struct Destination {
    const Book& b;
    const Language& model;
    int n,u;
    vector<uint8_t> codes;
    vector<int> local;
    vector<int16_t> matrix;
    vector<array<int,20>> next;
    array<vector<int>,20> shelf;
    vector<vector<int>> exact;
    vector<int> seen;
    int stamp=0;
    Destination(const Book& t,const Language& m,int largest):
        b(t),model(m),n(b.size()),codes(n),local(n),next(n+1),exact(largest+1),seen(n) {
        unordered_map<int,int> uniq;
        for(int i=0;i<n;i++){
            int id=b.words[i],v=m.dict[id].value;
            local[i]=uniq.emplace(id,int(uniq.size())).first->second;
            codes[i]=uint8_t(cls(v));
            if(v>0) {
                if(v<=largest)exact[v].push_back(i);
                shelf[codes[i]].push_back(i);
            }
        }
        u=uniq.size();
        matrix.assign(size_t(u)*u,INT16_MAX);
        next[n].fill(n);
        for(int i=n-1;i>=0;i--){
            next[i]=next[i+1];
            if(codes[i])next[i][codes[i]]=i;
        }
    }
    int join(int i,int j){
        int16_t& p=matrix[local[i]*u+local[j]];
        if(p==INT16_MAX)p=int16_t(model.edge(b.words[i],b.words[j]));
        return p;
    }
    bool spaced(const Path24& a,bool increasing) {
        ++stamp;
        for(int i=0;i<L;i+=W){
            int copied=0;
            for(int j=i+1;j<i+W;j++)copied+=(a[j-1]+1==a[j]);
            if(copied>3)return false;
            if(!increasing){
                int count=0;
                for (int j=i;j<i+W;j++){
                    int& z=seen[a[j]];
                    if(z!=stamp){z=stamp;count++;}
                }
                if(count<8)return false; // second half must contribute 8 new addresses
            }
        }
        return true;
    }
};

// A byte denotes a residue in 1..19. A zero in the destination never matches.
// Skip eight positions when no pair of bytes is equal. Verify individual bytes
// for every possible equality, including any false positives of the word test.
int together(const Input& s,const Destination& d,Path24& a){
    int end=min(d.n,int(s.codes.size())),j=0,i=0;
    constexpr uint64_t ones=UINT64_C(0x0101010101010101),top=ones<<7;
    for(;i+8<=end;i+=8){
        uint64_t x,y;
        memcpy(&x,s.codes.data()+i,8);
        memcpy(&y,d.codes.data()+i,8);
        x^=y;
        if(((x-ones)&(~x)&top)==0)continue;
        for(int k=i;k<i+8;k++)if(s.codes[k]==d.codes[k]){
            a[j++]=k;
            if(j==L)return j;
        }
    }
    for(;i<end;i++)if(s.codes[i]==d.codes[i]){
        a[j++]=i;
        if(j==L)break;
    }
    return j;
}

template<int method>
inline int follow(const Input& s,const Destination& d,Path24& a){
    if(method==ALIGN)return together(s,d,a);
    int previous=-1;
    for(int i=0;i<L;i++){
        int v=s.v[i],p=-1;
        if(method!=CHOICE && v<=0)return i;
        if constexpr(method==ADDRESS)p=v-1;
        if constexpr(method==SUM)p=previous+v;
        if constexpr(method==SMALL)p=previous+s.sm[i];
        if constexpr(method==PARA) {
            if(i>=int(d.b.ends.size()))return i;
            int lo=i==0?0:d.b.ends[i-1],len=d.b.ends[i]-lo;
            if(len<=0)return i;
            p=lo+(v-1)%len;
        }
        if constexpr(method==EXACT) {
            const auto& loc=d.exact[v];
            auto z=upper_bound(loc.begin(),loc.end(),previous);
            if(z==loc.end())return i;
            p=*z;
        }
        if constexpr(method==CLASS)p=d.next[previous+1][s.sm[i]];
        if constexpr(method==CHOICE) {
            if(!s.odd[i])return i;
            const auto& list=d.shelf[s.odd[i]];
            if(list.empty())return i;
            p=list[(s.even[i]-1)%int(list.size())];
        }
        if(p<0||p>=d.n)return i;
        a[i]=p;previous=p;
    }
    return L;
}

// Each source occurs once per destination. Destination-local retention of
// three different sources is sufficient since no more than two earlier
// source IDs can be unavailable. The converse holds for retained targets.
struct Candidate {
    int score=BAD,source=-1,target=-1;
    bool better(const Candidate& x)const{
        if(score!=x.score)return score>x.score;
        if(source!=x.source)return source<x.source;
        return target<x.target;
    }
    void take(const Candidate& x){if(x.better(*this))*this=x;}
};
struct BestThree {
    array<Candidate,3> a;
    void insert(const Candidate& x) {
        if(!x.better(a[2]))return;
        if(x.better(a[0])){a[2]=a[1];a[1]=a[0];a[0]=x;}
        else if(x.better(a[1])){a[2]=a[1];a[1]=x;}
        else a[2]=x;
    }
};
struct Counts {
    int64_t twelve=0,complete=0,eligible=0;
    void add(const Counts& c){
        twelve+=c.twelve; complete+=c.complete;eligible+=c.eligible;
    }
};
struct Partial {
    BestThree local;
    Candidate names;
    Counts books,names_count;
};

template<int M>
inline void submit(Partial& tally,const Input& s,Destination& d,int si,int ti,bool names) {
    Path24 a;
    const int got=follow<M>(s,d,a);
    if(got<W)return;
    Counts& counts=names?tally.names_count:tally.books;
    counts.twelve++;
    if(got<L)return;
    counts.complete++;
    if(!d.spaced(a,M!=ADDRESS && M!=CHOICE))return;
    counts.eligible++;
    int prefix=score(W-1,[&](int j){return d.join(a[j],a[j+1]);});
    Candidate x={prefix,si,ti};
    if(names)tally.names.take(x);
    else tally.local.insert(x);
}

struct Global {
    Candidate best,names;
    vector<BestThree> ar,fa;
    Counts books,names_count;
    explicit Global(int src):ar(src),fa(src){}
    void merge(const Partial& t,const Book& b) {
        best.take(t.local.a[0]);
        names.take(t.names);
        books.add(t.books);
        names_count.add(t.names_count);
        if(b.lang!="ar" && b.lang!="fa")return;
        auto& group=b.lang=="ar"?ar:fa;
        for(auto& q:t.local.a)if(q.score!=BAD)group[q.source].insert(q);
    }
    static Candidate pick(const vector<BestThree>& group,Candidate x,Candidate y={}) {
        Candidate next;
        for(auto& row:group)for(auto& q:row.a)
            if(q.source!=x.source && q.target!=x.target && q.source!=y.source && q.target!=y.target)
                next.take(q);
        return next;
    }
    array<Candidate,4> four()const{
        Candidate second=pick(ar,best);
        return {best,second,pick(fa,best,second),names};
    }
};

int main(int argc,char** argv){
    check(argc==5,"opening CACHE OUTPUT_DIRECTORY TRIALS_INCLUDING_ORIGINAL THREADS");
    string dir=argv[1],out=argv[2];
    int nthreads=stoi(argv[4]),ntrials=stoi(argv[3]);
    check(nthreads>=1&&nthreads<=32&&ntrials>=1&&ntrials<=200,"job size");
    Language model(dir);
    auto orders=permutations(dir,ntrials);
    check(int(orders.size())==ntrials,"insufficient orders");
    vector<Book> bb,bh;
    eachbook(dir,[&](Book& b){
        if(b.pin==b.family){
            if(b.pin.substr(0,2)=="BB")bb.push_back(std::move(b));
            else if(b.pin.substr(0,2)=="BH")bh.push_back(std::move(b));
        }
    });
    auto earlier=[](const Book& x,const Book& y){return x.pin<y.pin;};
    sort(bb.begin(),bb.end(),earlier);sort(bh.begin(),bh.end(),earlier);
    check(!bb.empty()&&!bh.empty(),"check inputs");
    int largest=0,maxLen=L;
    vector<int> tasks(bh.size());
    iota(tasks.begin(),tasks.end(),0);
    for(auto& b:bh)maxLen=max(maxLen,b.size());
    sort(tasks.begin(),tasks.end(),[&](int i,int j){return bh[i].size()>bh[j].size();});
    vector<vector<Input>> feeds;
    vector<string> labels;
    auto add=[&](const string& key,const vector<int>& values){
        for(int x:values)largest=max(largest,x);
        labels.push_back(key);
        feeds.emplace_back();
        feeds.back().reserve(ntrials);
        for(auto& p:orders)feeds.back().emplace_back(values,p,maxLen);
    };
    for(auto& b:bb){
        vector<int> values;
        for(auto id:b.words)values.push_back(model.dict.at(id).value);
        add(b.pin,values);
    }
    ifstream names_file(dir+"/names.tsv");
    vector<int> names;
    int v;
    while(names_file>>v)names.push_back(v);
    check(names.size()==361,"names list");
    add("names",names);
    int ns=bb.size(),nt=bh.size();
    cout<<"Books "<<ns<<"+1 by "<<nt<<", "<<ntrials<<" orders, "<<nthreads<<" threads"<<endl;

    vector<Global> results;
    for(int i=0;i<METHODS*ntrials;i++)results.emplace_back(ns);
    mutex update;
    atomic<int> next{0};
    int finished=0;
    const auto start=chrono::steady_clock::now();
    auto worker=[&](){
        for(;;){
            int k=next.fetch_add(1);
            if(k>=nt)return;
            int t=tasks[k];
            Destination d(bh[t],model,largest);
            vector<Partial> work(ntrials*METHODS);
            for(int s=0;s<=ns;s++){
                for(int r=0;r<ntrials;r++){
                    const auto& f=feeds[s][r];
                    auto* z=work.data()+r*METHODS;
                    submit<ADDRESS>(z[ADDRESS],f,d,s,t,s==ns);
                    submit<SUM>(z[SUM],f,d,s,t,s==ns);
                    submit<SMALL>(z[SMALL],f,d,s,t,s==ns);
                    submit<PARA>(z[PARA],f,d,s,t,s==ns);
                    submit<EXACT>(z[EXACT],f,d,s,t,s==ns);
                    submit<CLASS>(z[CLASS],f,d,s,t,s==ns);
                    submit<CHOICE>(z[CHOICE],f,d,s,t,s==ns);
                    submit<ALIGN>(z[ALIGN],f,d,s,t,s==ns);
                }
            }
            lock_guard<mutex> guard(update);
            for(size_t i=0;i<work.size();i++)results[i].merge(work[i],bh[t]);
            if(++finished%500==0||finished==nt||finished==10)
                cout<<"Destinations "<<finished<<" / "<<nt<<" elapsed "
                    <<chrono::duration_cast<chrono::seconds>(chrono::steady_clock::now()-start).count()<<" s"<<endl;
        }
    };
    vector<thread> team;
    for(int i=0;i<nthreads;i++)team.emplace_back(worker);
    for(auto& t:team)t.join();
    check(finished==nt,"unfinished");
    ofstream selected(out+"/shortlist.csv"),table(out+"/census.csv");
    selected<<"order,method,slot,source,destination,opening_score\n";
    table<<"order,method,source_type,attempted,reached12,reached24,eligible\n";
    for(int r=0;r<ntrials;r++)for(int j=0;j<METHODS;j++){
        auto& res=results[r*METHODS+j];
        auto slots=res.four();
        for(int k=0;k<4;k++){
            auto& z=slots[k];
            selected<<r<<','<<METHODS_NAMES[j]<<','<<SLOTS[k]<<',';
            if(z.score==BAD)selected<<",,\n";
            else selected<<labels[z.source]<<','<<bh[z.target].pin<<','<<z.score<<'\n';
        }
        for(int k=0;k<2;k++){
            auto c=k?res.names_count:res.books;
            table<<r<<','<<METHODS_NAMES[j]<<','<<(k?"names":"books")<<','<<nt*(k?1:ns)
                <<','<<c.twelve<<','<<c.complete<<','<<c.eligible<<'\n';
        }
    }
    check(selected.good()&&table.good(),"output files");
}
