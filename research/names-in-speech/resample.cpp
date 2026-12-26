// Conditional comparisons for preselected literary passages.
// Numeric input prepared and independently checked by simulate.py.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <string>
#include <map>
#include <numeric>
#include <random>
#include <tuple>
#include <unordered_set>
#include <vector>
using namespace std;

constexpr int N=361,G=19,M=24;
constexpr double NEG=-1e60;
int V,F;
bool edges=false,closing=false;
array<int,N> ending_rank;
vector<int> inspect;
using Names=array<int,M>;
using Pos=array<int,N>;
struct Context {
    array<double,N> worth;
    vector<double> pair;
};
Context model[2];
struct Passage {
    int no,half,family,group,n,lang,edge=0;
    Names names{},gap{},hub{};
    array<double,M> disc{};
};
vector<Passage> passages;
vector<vector<int>> rows;
vector<unsigned char> blocked;
mt19937_64 gen(947316086);
double uniform01(){return (gen()>>11)*0x1.0p-53;}
int pick(int n){return int(n*uniform01());}
template<class T> void mix(T& a){
    for(int i=int(a.size())-1;i>0;--i)swap(a[i],a[pick(i+1)]);
}

void read_data(){
    int P;
    cin>>V>>F>>P;
    assert(cin && V>1 && V<8192 && F>1 && P>0);
    rows.resize(V);
    for(auto& a:rows){
        int n; cin>>n; a.resize(n);
        for(int& x:a){cin>>x;assert(0<=x && x<N);}
    }
    blocked.assign(V*V,0);
    int count;cin>>count;
    while(count--){int k;cin>>k;blocked.at(k)=1;}
    for(auto& m:model){
        for(double& x:m.worth)cin>>x;
        m.pair.resize(2*V*V);
        for(int j=0;j<V*2;++j){
            double miss;cin>>miss;
            fill_n(m.pair.begin()+j*V,V,miss);
        }
        cin>>count;
        while(count--){int k;double f;cin>>k>>f;m.pair.at(k)=f;}
    }
    passages.resize(P);
    for(auto& p:passages){
        cin>>p.no>>p.group>>p.half>>p.family>>p.lang>>p.n;
        assert(p.n>=4 && p.n<=M && p.group>=0 && p.group<=1 &&
               p.half>=0 && p.half<=1 && p.family>=0 && p.family<F);
        for(int i=0;i<p.n;++i){cin>>p.names[i];assert(0<=p.names[i] && p.names[i]<V-1);}
        for(int i=0;i<p.n;++i){cin>>p.gap[i];assert(p.gap[i]==0||p.gap[i]==1);}
        for(int i=0;i<p.n;++i)cin>>p.disc[i];
    }
    if(edges)for(auto& p:passages){cin>>p.edge;assert(p.edge==0||p.edge==1);}
    assert(cin);
}

array<double,M> predicted(const Passage& p,const Names& a){
    const auto& pair=model[p.half].pair;
    array<double,M> d{};
    int prev=V-1;
    for(int j=0;j<p.n;++j){
        d[j]=max(0.,pair[(prev*2+p.gap[j])*V+a[j]]);
        prev=a[j];
    }
    return d;
}

Names redeal(const Passage& p,Names a,int hold=0){
    const auto& pair=model[p.half].pair;
    auto fit=[&](){
        int prev=V-1;
        double f=0;
        for(int j=0;j<p.n;++j){
            f+=pair[(prev*2+p.gap[j])*V+a[j]];
            prev=a[j];
        }
        return f+pair[(prev*2+1)*V+V-1];
    };
    double now=fit();
    for(int i=0;i<p.n*3;++i){
        int j=pick(p.n-hold),k=pick(p.n-hold);
        if(a[j]==a[k])continue;
        swap(a[j],a[k]);
        double next=fit();
        if(next>=now||uniform01()<exp2(next-now))now=next;
        else swap(a[j],a[k]);
    }
    return a;
}

struct Node{
    int slot,pos,row,parent;
    double best,b2,b3,b4,credit;
};
struct Record{
    vector<array<double,3>> sums;
    unordered_set<uint64_t> fours;
    map<int,double> credit;
    int count=0, winning=0, final_word=0, available=0;
    Record():sums(edges?0:F){}
};
struct Scores{Record part[2][2];};

void add(const Passage& p,const Names& ids,const array<double,M>& disc,
         const Pos& pos,Record& record,bool audit){
    const auto& worth=model[p.half].worth;
    bool available=false;
    static vector<Node> table;
    table.clear();
    array<int,M+1> at{};
    int end=-1;
    double top=0, t3=0, t4=0;
    auto permit=[&](const Node& u,int slot,int loc){
        return loc>u.pos && loc-u.pos<=6 && !blocked[ids[u.slot]*V+ids[slot]];
    };
    for(int k=0;k<p.n;++k){
        int f=ids[k];
        for(int row:rows[f]){
            int loc=pos[row];
            Node u{k,loc,row,-1,-2.0*k,NEG,NEG,NEG,0};
            for(int j=at[max(0,k-4)];j<at[k];++j){
                const Node& l=table[j];
                if(!permit(l,k,loc))continue;
                double gain=worth[row]-disc[k]-(loc-l.pos);
                double cost=2*(k-l.slot-1);
                double y=l.best+gain-cost;
                if(y>u.best){u.best=y;u.parent=j;u.credit=gain;}
                u.b2=max(u.b2,y);
                u.b3=max(u.b3,l.b2+gain-cost);
                u.b4=max(u.b4,l.b3+gain-cost);
                if(edges || l.b3 < -1e40)continue;
                // Enumerate every admissible path of four regardless of penalty.
                for(int i=at[max(0,l.slot-4)];i<at[l.slot];++i){
                    const auto& a=table[i];
                    if(a.b2 < -1e40 || !permit(a,l.slot,l.pos))continue;
                    for(int h=at[max(0,a.slot-4)];h<at[a.slot];++h){
                        const auto& b=table[h];
                        if(permit(b,a.slot,a.pos)){
                            uint64_t z=ids[b.slot];
                            for(int id:{ids[a.slot],ids[l.slot],f})z=(z<<16)|id;
                            record.fours.insert(z);
                        }
                    }
                }
            }
            const double rest=2*(p.n-k-1);
            if(u.best-rest>top){top=u.best-rest;end=int(table.size());}
            t3=max(t3,u.b3-rest);
            t4=max(t4,u.b4-rest);
            if(edges && p.edge && k==p.n-1 && u.b4>0)available=true;
            table.push_back(u);
        }
        at[k+1]=int(table.size());
    }
    assert(t4<=t3+1e-9 && t3<=top+1e-9);
    if(edges){
        int len=0;
        for(int j=end;j!=-1;j=table[j].parent)++len;
        if(len>=4){
            record.winning++;
            if(p.edge && table[end].slot==p.n-1)++record.final_word;
        }
        if(t4>0)++record.count;
        if(available)++record.available;
        return;
    }
    for(int j=end;j!=-1;j=table[j].parent){
        const auto& a=table[j];
        if(a.parent==-1)break;
        int key=ids[table[a.parent].slot]*V+ids[a.slot];
        double& best=record.credit[key];
        best=max(best,a.credit);
    }
    if(top>0){
        auto& x=record.sums[p.family];
        x[0]+=top;x[1]+=t3;x[2]+=t4;
    }
    if(t4>0)record.count++;
    if(audit)cout<<"audit,"<<p.no<<','<<top<<','<<t3<<','<<t4<<'\n';
}

struct Summary {
    array<double,3> bits{};
    int fam=0, positive=0, n4=0;
    double credit=0;
};
Summary summarize(Scores& s,int group,int half){
    Summary v;
    map<int,double> credits;
    unordered_set<uint64_t> fours;
    for(int h=0;h<2;++h){
        if(half<2 && half!=h)continue;
        const auto& w=s.part[group][h];
        array<double,3> a{},b{},total{};
        for(const auto& p:w.sums){
            if(p[0]<=0)continue;
            if(p[2]>0)v.fam++;
            for(int i=0;i<3;++i){
                double x=min(16.,p[i]);
                total[i]+=x;
                if(x>a[i]){b[i]=a[i];a[i]=x;}
                else if(x>b[i])b[i]=x;
            }
        }
        for(int i=0;i<3;++i)v.bits[i]+=total[i]-a[i]-b[i];
        for(auto [k,x]:w.credit)credits[k]=max(credits[k],x);
        fours.insert(w.fours.begin(),w.fours.end());
        v.positive+=w.count;
    }
    for(auto [k,x]:credits)v.credit+=x;
    v.n4=int(fours.size());
    return v;
}

// At a shared name exchange suffixes of equal length and matching gap pattern.
// Work from last pivot to first, so each pivot retains its original identity
// until it is used. Every directed edge, boundary and gap class survives.
using Slot=pair<int,int>; // passage index, position after pivot
using Buckets=vector<vector<Slot>>;
Buckets buckets(bool phrase,bool fixed_edge=false){
    map<tuple<int,int,int,int,int,unsigned>,vector<Slot>> d;
    for(int i=0;i<int(passages.size());++i){
        const auto& p=passages[i];
        unsigned suffix=1;
        for(int k=p.n-1;k>=2;--k){
            suffix=2*suffix+p.gap[k];
            if(phrase && !p.gap[k])continue;
            d[{p.n-k,p.group,p.half,p.lang*2+(fixed_edge?p.edge:0),p.names[k-1],2*suffix+p.gap[k-1]}].emplace_back(i,k);
        }
    }
    Buckets z;
    for(const auto& kv:d)if(kv.second.size()>1)z.push_back(kv.second);
    return z;
}
void exchange_suffix(vector<Names>& a,const Buckets& bins){
    for(int i=0;i<int(a.size());++i)a[i]=passages[i].names;
    for(auto& bin:bins)for(int i=int(bin.size())-1;i>0;--i){
        auto [u,p]=bin[i];
        auto [v,q]=bin[pick(i+1)];
        if(u==v)continue;
        assert(a[u][p-1]==a[v][q-1] && passages[u].n-p==passages[v].n-q);
        for(int j=0;j<passages[u].n-p;++j)swap(a[u][p+j],a[v][q+j]);
    }
}

Pos arrangement(int style){
    Pos pos;
    iota(pos.begin(),pos.end(),0);
    if(style==-1)reverse(pos.begin(),pos.end());
    if(style==12){
        for(int g=0;g<N;g+=G)for(int k=g;k<g+G;k+=5){
            vector<int> a(ending_rank.begin()+k,ending_rank.begin()+min(k+5,g+G));
            mix(a);
            for(int j=0;j<int(a.size());++j)pos[ending_rank[k+j]]=a[j];
        }
        return pos;
    }
    if(style<1||style>4)return pos;
    for(int g=0;g<N;g+=G){
        if(style==4){
            int d=pick(G);
            for(int k=0;k<G;++k)pos[g+k]=g+(k+d)%G;
        }else{
            vector<int> parts;
            for(int i=0;i<G;i+=style)parts.push_back(i);
            mix(parts);
            int dest=g;
            for(int b:parts)for(int j=b;j<min(b+style,G);++j)pos[g+j]=dest++;
            assert(dest==g+G);
        }
    }
    return pos;
}

void run(int style,int draws){
    bool pivot=style>=6 && style<=9;
    bool modelled=style==5||style==10||style==11;
    auto bins=pivot ? buckets(style==7||style==9,style>=8) : Buckets();
    vector<Names> alt(passages.size());
    int hold=max(0,style-9);
    if(modelled && hold)for(auto& p:passages)p.hub=redeal(p,p.names,hold);
    for(int draw=0;draw<draws;++draw){
        Scores scores;
        Pos pos=arrangement(style);
        int moved[2][2]{};
        if(pivot)exchange_suffix(alt,bins);
        int moved_rows=0;
        vector<int> changes;
        int z=0;
        if(closing)for(int r=0;r<N;++r)if(pos[r]!=r)++moved_rows;
        for(int i=0;i<int(passages.size());++i){
            const auto& p=passages[i];
            const Names& ids=pivot ? alt[i] : modelled ? redeal(p,p.hub,hold) : p.names;
            if(modelled && hold)assert(equal(ids.begin()+p.n-hold,ids.begin()+p.n,p.names.begin()+p.n-hold));
            auto disc=(modelled||pivot) ? predicted(p,ids) : p.disc;
            auto& rec=scores.part[p.group][p.half];
            int before=rec.winning,was=rec.final_word;
            if(ids!=p.names)++moved[p.group][p.half];
            add(p,ids,disc,pos,rec,style==0 && !edges);
            if(z<int(inspect.size()) && i==inspect[z]){
                bool changed=ids!=p.names;
                for(int k=0;k<p.n;++k)for(int r:rows[p.names[k]])if(pos[r]!=r)changed=true;
                changes.push_back(int(changed)+2*(rec.winning-before)+4*(rec.final_word-was));
                ++z;
            }
        }
        if(edges){
            cout<<style<<','<<draw;
            for(int g:{0,1})for(int h:{0,1}){
                const auto& r=scores.part[g][h];
                cout<<','<<r.winning<<','<<r.final_word<<','<<r.count<<','<<r.available;
            }
            if(closing){
                assert(z==int(inspect.size()));
                cout<<','<<moved_rows<<','<<moved[0][0]+moved[0][1]+moved[1][0]+moved[1][1];
                for(int x:changes)cout<<','<<x;
            }
            cout<<'\n';
            continue;
        }
        for(int g:{0,1})for(int h:{0,1,2}){
            auto s=summarize(scores,g,h);
            int changed=h==2?moved[g][0]+moved[g][1]:moved[g][h];
            cout<<style<<','<<draw<<','<<g<<','<<h<<','
                <<s.bits[0]<<','<<s.bits[1]<<','<<s.bits[2]<<','
                <<s.credit<<','<<s.n4<<','<<s.fam<<','<<s.positive<<','<<changed<<'\n';
        }
    }
    cout.flush();
}
int main(int argc,char** argv){
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    cout<<setprecision(14);
    closing=argc>3 && string(argv[3])=="closing";
    edges=closing || (argc>3 && string(argv[3])=="ends");
    read_data();
    if(closing){
        int n;
        cin>>n;
        inspect.resize(n);
        for(int& i:inspect)cin>>i;
        for(int& i:ending_rank)cin>>i;
        assert(cin && is_sorted(inspect.begin(),inspect.end()));
        for(int k=0;k<N;k+=G){
            Pos c=ending_rank;
            sort(c.begin()+k,c.begin()+k+G);
            for(int j=k;j<k+G;++j)assert(c[j]==j);
        }
    }
    for(auto& p:passages){
        auto disc=predicted(p,p.names);
        for(int k=0;k<p.n;++k)assert(abs(disc[k]-p.disc[k])<1e-9);
        p.hub=redeal(p,p.names);
    }
    int n=argc>1 ? stoi(argv[1]) : 9999, k=argc>2 ? stoi(argv[2]) : 1999;
    assert(n>0 && k>0);
    for(int style:{0,-1,1,2,3,4,5,6,7,8,9,10,11,12}){
        if(!closing && style>7)break;
        gen.seed(42929891+style);
        run(style,style<=0?1:style<=(edges?1:4)?n:k);
    }
}
