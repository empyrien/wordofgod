// Whole abjad steps into three alternative measures of a target paragraph.
#include "order.hpp"
#include <thread>
#include <atomic>
#include <random>
#include <numeric>
using namespace reading;
constexpr int LEN=52, SEQS=100;
constexpr uint64_t SEED=2412202603ULL;
const string names[]={"exact","crossing","fresh"};
struct Node {
    int match=-1;
    int next[LEN+1]{};
};
struct Scale {
    string label;
    array<int,LEN+1> end{};
    vector<int> cover;
    void read(ifstream& f){
        f>>label;
        cover.push_back(0);
        for(int j=1;j<=LEN;j++){
            int x;
            f>>x;check(x>0,"word without a charge");
            end[j]=x+end[j-1];
            cover.insert(cover.end(),x,j);
        }
        check(int(cover.size())==end[LEN]+1,"cost error");
    }
};
struct Trial {
    int prefixes[6][SEQS]{},natural[6][SEQS]{};
};
struct Hit{int scale,method,which,start,consumed;string pin;};
struct Data {
    vector<Node> path;
    Scale charges[2];
    string label[SEQS];
    explicit Data(const string& dir){
        ifstream f(dir+"/paragraph.tsv");
        check(f.good(),"missing inputs");
        for(auto& x:charges)x.read(f);
        path.emplace_back();
        for(int i=0;i<SEQS;i++){
            int len;f>>label[i]>>len;
            int q=0;
            for(int j=0;j<len;j++){
                int k;f>>k;
                check(k>0&&k<=LEN,"bad address");
                if(!path[q].next[k]){
                    path[q].next[k]=path.size();
                    path.emplace_back();
                }
                q=path[q].next[k];
            }
            check(path[q].match==-1,"duplicate pattern");
            path[q].match=i;
        }
        check(bool(f),"incomplete masks");
    }
    template<int rule> inline void search(const vector<int>& vals,const string& pin,int variant,
              Trial& result,vector<Hit>* hits) const {
        const int n=vals.size(),id=3*variant+rule;
        auto& c=charges[variant];
        int total=c.end[LEN];
        for(int a=0;a<n;a++){
            int q=0,pos=0,i=a;
            for(;;){
                int tag=path[q].match;
                if(tag!=-1)result.prefixes[id][tag]++;
                if(pos==total || i==n || pos+vals[i]>total){
                    if(tag!=-1){
                        result.natural[id][tag]++;
                        if(hits){
                            int taken=i-a+int(pos!=total && i<n);
                            hits->push_back({variant,rule,tag,a+1,taken,pin});
                        }
                    }
                    break;
                }
                if(vals[i]<=0)break;
                pos+=vals[i++];
                int slot=c.cover[pos];
                if(rule==0 && pos!=c.end[slot])break;
                q=path[q].next[slot];
                if(q==0)break;
                if(rule==2)pos=c.end[slot];
            }
        }
    }
};
struct Record {string k;vector<int> a;};

static inline int draw(mt19937_64& gen,int span){
    uint64_t limit=(-uint64_t(span))%span;
    uint64_t x;
    do x=gen();while(x<limit);
    return int(x%span);
}

int main(int argc,char**argv){
    check(argc==4||argc==5,"mass_scan CACHE OUTPUT_DIRECTORY THREADS [toy]");
    string root=argv[1],out=argv[2];
    bool toy=argc==5;
    int ntrials=toy?1:200;
    int nthreads=stoi(argv[3]);
    check(nthreads>0&&nthreads<=16,"thread range");
    Data data(out);
    vector<Record> books;
    if(toy){
        ifstream f(out+"/synthetic.tsv");
        string pin;int n;
        while(f>>pin>>n){
            vector<int> nums(n);
            for(auto& x:nums)f>>x;
            books.push_back({pin,std::move(nums)});
        }
    }else{
        auto dict=vocabulary(root);
        eachbook(root,[&](Book& b){
            if(b.pin.substr(0,2)=="AB"||b.family=="BH00001")return;
            for(int& i:b.words)i=max(0,dict[i].value);
            books.push_back({b.pin,std::move(b.words)});
        });
        check(books.size()==12311,"record count");
    }
    sort(books.begin(),books.end(),[](auto& a,auto& b){return a.k<b.k;});
    vector<Trial> tally(ntrials);
    vector<Hit> hits;
    atomic<int> next{0},done{0};
    auto worker=[&](){
        for(;;){
            int r=next++;
            if(r>=ntrials)return;
            mt19937_64 gen(SEED+r);
            vector<int> z;
            for(auto& b:books){
                z=b.a;
                if(r)for(int j=int(z.size())-1;j>0;j--)swap(z[j],z[draw(gen,j+1)]);
                for(int variant=0;variant<2;variant++){
                    data.search<0>(z,b.k,variant,tally[r],r?nullptr:&hits);
                    data.search<1>(z,b.k,variant,tally[r],r?nullptr:&hits);
                    data.search<2>(z,b.k,variant,tally[r],r?nullptr:&hits);
                }
            }
            int f=++done;
            if(f%20==0||f==ntrials)cout<<"Completed "<<f<<" / "<<ntrials<<endl;
        }
    };
    vector<thread> crew;
    for(int j=0;j<nthreads;j++)crew.emplace_back(worker);
    for(auto& t:crew)t.join();
    ofstream tables(out+"/mass-counts.csv"),m(out+"/mass-hits.csv"),ref(out+"/mass-ranks.csv");
    tables<<"spelling,method,label,prefixes,natural\n";
    m<<"spelling,method,label,source,start,consumed\n";
    for(auto& entry:hits)
        m<<data.charges[entry.scale].label<<','<<names[entry.method]<<','<<data.label[entry.which]<<','
          <<entry.pin<<','<<entry.start<<','<<entry.consumed<<'\n';
    ref<<"trial,spelling,method,exercises,alternatives,difference\n";
    for(int r=0;r<ntrials;r++)for(int t=0;t<6;t++){
        auto& b=tally[r];
        int x=0,y=0;
        for(int i=0;i<SEQS;i++){
            if(b.natural[t][i]){
                if(data.label[i].back()=='e')x++;else y++;
            }
            if(!r)tables<<data.charges[t/3].label<<','<<names[t%3]<<','<<data.label[i]<<','
                         <<b.prefixes[t][i]<<','<<b.natural[t][i]<<'\n';
        }
        ref<<r<<','<<data.charges[t/3].label<<','<<names[t%3]<<','<<x<<','<<y<<','<<x-y<<'\n';
    }
    check(ref.good()&&tables.good()&&m.good(),"missing results");
}
