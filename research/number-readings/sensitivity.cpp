// Compare a single insertion with every in-destination rival. All other destinations
// are unchanged, so the frozen external maximum represents them exactly.
#include "order.hpp"
#include <map>
#include <tuple>
using namespace reading;
using Fragment=array<int,24>;
struct Test{string pin,lang;int start;Fragment words;};
int main(int argc,char** argv){
    check(argc==3,"sensitivity CACHE LOCAL_POWER_DIRECTORY");
    Language model(argv[1]);
    string dir=argv[2];
    ifstream in(dir+"/local.tsv");
    int n=0;
    in>>n;
    check(n>0,"no plants");
    vector<Test> held(n);
    ofstream out(dir+"/reference.csv");
    out<<"pin,lang,start,intact,moved,ending\n";
    for(auto& x:held){
        in>>x.pin>>x.lang>>x.start;
        for(int& v:x.words)in>>v;
        auto get=[&](int a,int b){return model.edge(x.words[a],x.words[b]);};
        auto block=[](int i){return array<int,4>{2,0,3,1}[i/3]*3+i%3;};
        int intact=score(11,[&](int i){return get(i,i+1);});
        int moved=score(11,[&](int i){return get(block(i),block(i+1));});
        int ending=score(12,[&](int i){return get(i+11,i+12);});
        out<<x.pin<<','<<x.lang<<','<<x.start<<','<<intact<<','<<moved<<','<<ending<<'\n';
    }
    ofstream r(dir+"/placed.csv");
    r<<"method,pin,lang,winner,target,opening_score,won,verified24\n";
    for(int j=0;j<4;j++){
        string tag,secret,pin,other,d;
        int cutoff,size,ns;
        in>>tag>>secret>>pin>>other>>d>>cutoff>>size;
        check(in.good()&&size>=24&&d!=pin,"bad location");
        vector<int>w(size);
        for(auto& z:w)in>>z;
        in>>ns;
        map<string,Fragment> positions;
        for(int l=0;l<ns;l++){
            string k;
            in>>k;
            for(auto& i:positions[k])in>>i;
        }
        check(bool(in)&&positions.count(secret)==1,"missing addresses");
        auto& fixed=positions.at(secret);
        for(auto& x:held){
            // The same 24 distinct locations are replaced each time.
            for(int z=0;z<24;z++)w.at(fixed[z])=x.words[z];
            tuple<int,string,string> best={-cutoff,other,d};
            for(auto& f:positions){
                auto& p=f.second;
                int y=score(11,[&](int k){return model.edge(w.at(p[k]),w.at(p[k+1]));});
                best=min(best,make_tuple(-y,f.first,pin));
            }
            auto [minus,id,target]=best;
            bool ok=target==pin&&id==secret;
            if(ok)for(int k=0;k<24;k++)check(w.at(positions[id][k])==x.words[k],"word mismatch");
            r<<tag<<','<<x.pin<<','<<x.lang<<','<<id<<','<<target<<','<<-minus<<','<<ok<<','<<ok<<'\n';
        }
    }
    check(out.good()&&r.good(),"missing output");
}
