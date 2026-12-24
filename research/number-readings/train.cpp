// Train exclusively on AB books outside the withheld fifth.
// Use all within-block pair counts as exact expectations under a random order.
#include "order.hpp"
#include <unordered_map>
using namespace reading;

int main(int argc,char** argv) {
    check(argc==2,"train LOCAL_CACHE");
    string dir=argv[1];
    auto dict=vocabulary(dir);
    vector<int> stream;
    int books=0;
    eachbook(dir,[&](const Book& x){
        if (x.pin.substr(0,2)!="AB"||x.split==0)return;
        books++;
        stream.insert(stream.end(),x.words.begin(),x.words.begin()+(x.size()/W)*W);
    });
    cout<<"Training books "<<books<<", twelve-word blocks "<<stream.size()/W<<endl;
    ofstream out(dir+"/language.bin",ios::binary);
    for (int k=0;k<VIEWS;k++){
        unordered_map<uint64_t,uint64_t> counts;
        counts.reserve(k<3?4000000:400000);
        for(size_t i=0;i<stream.size();i+=W) {
            int l[W],r[W];
            for(int j=0;j<W;j++){
                auto& w=dict.at(stream[i+j]);
                l[j]=w.code[LEFT[k]];
                r[j]=w.code[RIGHT[k]];
            }
            for(int j=0;j<W;j++)for(int t=0;t<W;t++)if(t!=j)
                counts[key(l[j],r[t])]+=1+(uint64_t(j+1==t)<<32);
        }
        // 12 times the expectation is the number of ordered pairs of
        // occurrences in that block. This also counts repeated forms.
        vector<pair<uint64_t,int32_t>> items;
        for(auto& e:counts) {
            int obs=int(e.second>>32), expected12=int(e.second&0xffffffff);
            double q=100*log((12.0*obs+6.0)/(expected12+6.0));
            int z=clamp(int(lround(q)),-240,240);
            if(z)items.emplace_back(e.first,z);
        }
        sort(items.begin(),items.end());
        uint64_t n=items.size();
        out.write((char*)&n,8);
        for(auto& e:items){
            out.write((char*)&e.first,8);
            out.write((char*)&e.second,4);
        }
        cout<<k<<": counts "<<counts.size()<<", nonzero "<<n<<endl;
    }
    check(out.good(),"cannot write local model");
}
