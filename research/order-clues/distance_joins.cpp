// Write a score for each possible 2- through 19-word transition.
// Inputs are local integer codes for the features in distance_model.py.
#include <cstdint>
#include <cmath>
#include <array>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <stdexcept>
#include <vector>
using I=std::int32_t;
using U=std::uint64_t;
constexpr int roles=8, count=15;
using Word=std::array<I,roles>;
using Output=std::array<I,18>;

template<class T> void read_n(std::istream& s,T* a,std::size_t n) {
    if(n && !s.read(reinterpret_cast<char*>(a),sizeof(T)*n)) throw std::runtime_error("truncated inputs");
}
struct Model {
    std::array<I,4> header;
    Word sizes;
    std::array<std::array<I,2>,count> pairs;
    std::array<double,count+1> weights;
    std::unordered_map<U,double> rare;
    std::array<std::vector<double>,count> dense;
    explicit Model(const char *path) {
        std::ifstream f(path,std::ios::binary);
        read_n(f,header.data(),4);
        if(header[0]!=roles||header[1]!=count||header[2]<1||header[2]>8000000||header[3]!=10000)
            throw std::runtime_error("incorrect model");
        read_n(f,sizes.data(),roles);
        read_n(f,pairs.data(),pairs.size());
        read_n(f,weights.data(),weights.size());
        for (int i=0;i<roles;i++)
            if (sizes[i]<1 || (i && sizes[i]>2048)) throw std::runtime_error("incorrect dimensions");
        for(int j=0;j<count;j++) for(I ix:pairs[j])
            if(ix<(j?1:0)||ix>=roles||(!j && ix!=0)) throw std::runtime_error("unexpected feature");
        std::vector<U> keys(header[2]);
        std::vector<double> vals(keys.size());
        read_n(f,keys.data(),keys.size());
        read_n(f,vals.data(),vals.size());
        rare.reserve(keys.size());
        for(std::size_t k=0;k<keys.size();k++)rare.emplace(keys[k],weights[1]*vals[k]);
        for(int r=1;r<count;r++) {
            auto &ds=dense[r];
            ds.resize(sizes[pairs[r][0]]*sizes[pairs[r][1]]);
            read_n(f,ds.data(),ds.size());
            for(auto &v:ds)v*=weights[r+1];
        }
        if(f.peek()!=std::char_traits<char>::eof()) throw std::runtime_error("extra data");
    }
    I score(const Word& a,const Word& b) const {
        double ans=weights[0];
        const auto it=rare.find((U(a[0])<<32)+U(b[0]));
        if(it!=rare.end()) ans+=it->second;
        for(int r=1;r<count;r++) {
            const auto x=pairs[r][0],y=pairs[r][1];
            ans+=dense[r][a[x]*sizes[y]+b[y]];
        }
        return static_cast<I>(std::nearbyint(ans*header[3]));
    }
};

int main(int argc,char** argv) {
    if(argc!=4)return 2;
    const Model mdl(argv[1]);
    std::ifstream in(argv[2],std::ios::binary);
    std::ofstream out(argv[3],std::ios::binary);
    I docs;
    read_n(in,&docs,1);
    if(docs<1||docs>50000)return 3;
    for(I h=0;h<docs;h++){
        I n; read_n(in,&n,1);
        if(n<0||n>2000000)return 4;
        std::vector<Word> words(n);
        read_n(in,words.data(),n);
        for(const auto& q:words)for(int j=0;j<roles;j++)
            if(q[j]<0||q[j]>=mdl.sizes[j])return 5;
        std::vector<Output> scores(n);
        for(int i=0;i<n;i++) {
            for(int d=2;d<=19;d++)scores[i][d-2]=(i+d<n)?mdl.score(words[i],words[i+d]):0;
        }
        out.write(reinterpret_cast<const char*>(scores.data()),n*sizeof(Output));
        if(!out)return 6;
    }
    if(in.peek()!=std::char_traits<char>::eof())return 7;
}
