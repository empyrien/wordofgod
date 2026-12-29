// Conditional sampling with indivisible equal-value classes. See asked-tied-plan.md.
// clang++ -O3 -std=c++17 asked_tied.cpp -o "$PRIVATE/run"
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <random>
#include <utility>
#include <vector>
using namespace std;
using VI=vector<int>;
using VD=vector<double>;
using U=unsigned char;
constexpr int D=50;
constexpr int cap=1000000;
static_assert(sizeof(int)==4 && sizeof(double)==8);
constexpr double missing=numeric_limits<double>::quiet_NaN();

template<class T> vector<T> readn(istream &in,int n) {
    assert(0<=n && n<50000000);
    vector<T> a(n);
    in.read(reinterpret_cast<char *>(a.data()),size_t(n)*sizeof(T));
    assert(in);
    return a;
}
int read1(istream &in){return readn<int>(in,1)[0];}
void save(ofstream &out,const VD &v) {
    out.write(reinterpret_cast<const char *>(v.data()),sizeof(double)*v.size());assert(out);
}
double sample(mt19937_64 &g){return (g()>>11)*0x1p-53;}

// e[i,j] = total weight of all j-subsets of pool[i:].
// P(take i | j left) = w[i] * e[i+1,j-1] / e[i,j].
struct Law {
    VI pool;
    int k,m;
    vector<long double> prob;
    int count;
    Law(const VI &ids,int need,const VD &odds):pool(ids),k(need),m(int(pool.size())),
                prob(m*(k+1)),count(1) {
        assert(k>0 && k<m);
        vector<long double> dp(k+1,0);
        dp[0]=1;
        for(int i=m-1;i>=0;i--){
            long double w=odds[pool[i]];assert(w>0);
            for(int j=min(k,m-i);j>=1;j--){
                long double term=dp[j-1]*w;
                dp[j]+=term;assert(dp[j]>0 && isfinite(dp[j]));
                prob[i*(k+1)+j]=term/dp[j];
            }
        }
        int64_t ways=1;
        for(int i=1;i<=min(k,m-k) && ways<cap;i++)ways=ways*(m-i+1)/i;
        count=int(min<int64_t>(ways,cap));
    }

    void draw(vector<U>&on,mt19937_64 &gen)const{
        int need=k;
        for(int i=0;i<m;i++){
            bool take=need>0 && (m-i==need || sample(gen)<prob[i*(k+1)+need]);
            on[pool[i]]=U(take);need-=take;
        }
        assert(!need);
    }
};

struct Case {
    int n,cut,classes,width;
    VI id,closed,number,a,matrix,original,donor;
    vector<VI> reports;
    vector<U> overlap;
    vector<VI> positions;
    VI type;
    vector<vector<U>> seen;
    explicit Case(istream &in,int max_down) {
        n=read1(in);cut=read1(in);classes=read1(in);width=read1(in);
        id=readn<int>(in,n);closed=readn<int>(in,n);number=readn<int>(in,classes);
        a=readn<int>(in,n);matrix=readn<int>(in,width*width);original=readn<int>(in,n);
        donor=readn<int>(in,99);
        assert(0<max_down && max_down<1000000);
        int top=*max_element(number.begin(),number.end())+max_down;
        assert(top<1000000 && top>0);
        for(int j=0;j<=D;j++){
            reports.push_back(readn<int>(in,read1(in)));
            seen.emplace_back(top+1,0);
            for(int val:reports.back())if(val>0 && val<=top)seen.back()[val]=1;
        }
        overlap=readn<U>(in,classes*(D+1));positions.resize(classes);
        for(int i=0;i<n;i++){
            assert(id[i]>=0 && id[i]<classes && a[i]>=0 && a[i]<width);
            positions[id[i]].push_back(i);
        }
        for(const auto &p:positions){
            int bits=0;
            for(int i:p)bits|=(1<<closed[i]);
            type.push_back(int(p.size())*4+bits);
        }
    }
    bool chosen(int c,int r,int up,int down)const{
        int v=number[c];
        assert(up>0 && down>0 && v>0 && size_t(v+down)<seen[r].size());
        return (v>up && seen[r][v-up])||seen[r][v+down];
    }
    pair<double,int> score(const vector<U>&on,const vector<U>&free)const{
        int hist[5]={};int used=0;long long total=0;int k=0;
        for(int i=0;i<n;i++){
            int g=id[i];
            if(!on[g])continue;
            if(free[g]){
                assert(i>=cut);
                for(int j=0;j<min(used,5);j++){
                    int h=hist[j];if(i-h<=1)continue;
                    total+=matrix[a[h]*width+a[i]];k++;
                }
            }
            hist[used%5]=i;used++;
        }
        return {k?total/(1e6*k):0.0,k};
    }
};

struct Draws {
    VD details=VD(8,0);
    VD z;
    double first=missing;
    explicit Draws(int n):z(n,missing){}
};

double scale(VD &z,int n,bool apply,double &sd){
    double mu=accumulate(z.begin(),z.begin()+n,0.)/n,ss=0;
    for(int k=0;k<n;k++)ss+=(z[k]-mu)*(z[k]-mu);
    sd=sqrt(ss/n);
    if(sd<1e-12)sd=0;
    double u=sd?(z[0]-mu)/sd:0.;
    if(apply)for(int k=0;k<n;k++)z[k]=sd?(z[k]-mu)/sd:0.;
    return u;
}

Draws experiment(const Case &c,int report,int up,int down,int n,uint64_t seed) {
    Draws res(n);
    vector<U> on(c.classes),free(c.classes,0);
    map<int,VI> pools;
    VD odds(c.classes);
    for(int i=0;i<c.classes;i++){
        on[i]=U(c.chosen(i,report,up,down));
        if(c.positions[i][0]<c.cut || c.overlap[i*(D+1)+report])continue;
        int yes=0,total=0;
        for(int j=1;j<=D;j++){
            if(j==report || c.overlap[i*(D+1)+j])continue;
            yes+=c.chosen(i,j,up,down);total++;
        }
        double p=(yes+.5)/(total+1.);
        if(total<10 || p<=.02 || p>=.98)continue;
        odds[i]=p/(1-p);
        pools[c.type[i]].push_back(i);
    }
    const auto original=on;
    if(!report && up==31 && down==10)for(int j=0;j<c.n;j++)assert(c.original[j]==on[c.id[j]]);
    vector<Law> laws;
    int64_t possible=1;
    for(auto &entry:pools){
        const auto &pool=entry.second;
        int k=0;
        for(int j:pool)k+=on[j];
        if(!k || k==int(pool.size()))continue;
        laws.emplace_back(pool,k,odds);
        possible=min<int64_t>(cap,possible*laws.back().count);
        for(int j:pool)free[j]=1;
        res.details[0]+=pool.size();res.details[1]+=k;
    }
    res.details[2]=double(possible);
    for(int i=0;i<c.n;i++)res.details[3]+=on[c.id[i]];
    if(possible<100)return res;
    mt19937_64 gen(seed);
    for(int t=0;t<n;t++){
        if(t)for(const Law&law:laws)law.draw(on,gen);
        if(t==1){
            for(int j=0;j<c.cut;j++)assert(on[c.id[j]]==original[c.id[j]]);
            for(const auto &law:laws){
                int got=0;
                for(int g:law.pool){
                    got+=on[g];assert(free[g]);
                    for(int j:c.positions[g])assert(on[c.id[j]]==on[g]&&j>=c.cut);
                }
                assert(got==law.k);
            }
            for(int i=0;i<c.classes;i++)if(!free[i])assert(on[i]==original[i]);
        }
        auto [score,links]=c.score(on,free);
        res.z[t]=score;
        if(!t){res.details[4]=links;res.details[5]=score;}
    }
    double sd;
    res.first=scale(res.z,100,false,sd);
    scale(res.z,n,true,sd);
    res.details[6]=sd;res.details[7]=1;
    return res;
}

void test(){
    // All two-member sets from three. Expected mass ratio 2:4:8.
    Law law(VI{0,1,2},2,VD{1,2,4});
    assert(law.count==3);
    mt19937_64 gen(27152);
    vector<U> q{0,0,0,1}; VI count(3);
    for(int i=0;i<140000;i++){
        law.draw(q,gen);assert(q[3]==1&&q[0]+q[1]+q[2]==2);
        for(int j=0;j<3;j++)if(!q[j])count[j]++;
    }
    VI expected{80000,40000,20000};
    for(int j=0;j<3;j++)assert(abs(count[j]-expected[j])<1000);
    Law alone(VI{1,2},1,VD{3,1,1});
    for(int i=0;i<100;i++){
        q[0]=1;alone.draw(q,gen);assert(q[0]==1&&q[3]==1&&q[1]+q[2]==1);
    }
    // Synthetic reply: two head groups, eight tail-only doubletons; one of
    // the head groups repeats in the tail. All share one broad grammatical class.
    VI ids{0,1,1,0,0,1};
    for(int j=2;j<=9;j++){ids.push_back(j);ids.push_back(j);}
    ids.push_back(1);
    vector<U> on(10);
    on[0]=1;for(int j=2;j<=5;j++)on[j]=1;
    Law four(VI{2,3,4,5,6,7,8,9},4,VD(10,1));
    assert(four.count==70);
    for(int t=0;t<1000;t++){
        four.draw(on,gen);
        assert(on[ids[0]]&&on[ids[3]]&&on[ids[4]]&&!on[ids[1]]&&!on[ids.back()]);
        assert(accumulate(on.begin()+2,on.end(),0)==4);
        for(int j=6;j<22;j+=2)assert(on[ids[j]]==on[ids[j+1]]);
    }
    cout<<"conditional subset draws "<<count[0]<<" "<<count[1]<<" "<<count[2]<<endl;
}

int main(int argc,char **argv){
    test();if(argc==1)return 0;
    assert(argc==3);
    ifstream in(argv[1],ios::binary);ofstream out(argv[2],ios::binary);
    assert(in&&out);
    int n=read1(in);assert(n==1287);
    VI decoys=readn<int>(in,198);
    int max_down=10;
    for(int j=1;j<198;j+=2)max_down=max(max_down,decoys[j]);
    vector<VD> details,all,other;
    for(int i=0;i<n;i++){
        Case c(in,max_down);
        uint64_t seed=27152ULL+uint64_t(i)*201;
        auto result=experiment(c,0,31,10,1000,seed);
        details.push_back(result.details);
        all.push_back(result.z);
        VD others{result.first};
        for(int j=0;j<99;j++)
            others.push_back(experiment(c,c.donor[j],31,10,100,seed+1+j).first);
        for(int j=0;j<99;j++)
            others.push_back(experiment(c,0,decoys[2*j],decoys[2*j+1],100,seed+100+j).first);
        assert(others.size()==199);other.push_back(others);
        if(i%100==99)cout<<i+1<<" / "<<n<<endl;
    }
    assert(in.peek()==char_traits<char>::eof());
    for(auto &v:details)save(out,v);
    for(auto &v:all)save(out,v);
    for(auto &v:other)save(out,v);
}
