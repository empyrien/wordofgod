// Language ranker for the fixed experiment in opening-plan.md.
// Numeric token IDs only. All addresses are zero-based internally.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace reading {
using namespace std;

inline void check(bool x,const string& s) {
    if (!x) throw runtime_error(s);
}

constexpr int W=12, VIEWS=6;
constexpr int WEIGHTS[VIEWS]={4,2,2,1,1,1};
constexpr int LEFT[VIEWS]={0,0,2,1,2,2}, RIGHT[VIEWS]={0,1,0,1,1,2};

struct Form {
    int code[3]; // word, first two and last two normalized letters
    int value;
};

struct Book {
    string pin, family, lang;
    int split;
    vector<int> ends, words;
    int size()const {return int(words.size());}
};

inline vector<Form> vocabulary(const string& dir) {
    ifstream f(dir+"/codes.tsv");
    vector<Form> words(1);
    int x,a,p,s;
    while (f>>x>>a>>p>>s) {
        check(x==int(words.size()),"bad vocabulary row");
        words.push_back({{x,p,s},a});
    }
    check(!words.empty() && f.eof(),"bad vocabulary");
    return words;
}

template<typename Op> void eachbook(const string& dir,Op op){
    ifstream f(dir+"/records.tsv");
    check(f.good(),"missing numeric records");
    string line;
    while (getline(f,line)){
        istringstream row(line);
        Book x;
        int m,n;
        row>>x.pin>>x.family>>x.lang>>x.split>>m;
        x.ends.resize(m);
        for (int& j:x.ends)row>>j;
        row>>n;
        x.words.resize(n);
        for(int& j:x.words)row>>j;
        check(bool(row) && ((m==0 && n==0) || (m>0 && x.ends.back()==n)),"bad book "+x.pin);
        op(x);
    }
}

inline uint64_t mix(uint64_t x) {
    x^=x>>32;
    x*=UINT64_C(0xd6e8feb86659fd93);
    return x^(x>>32);
}
inline uint64_t key(int a,int b){return (uint64_t(a)<<32)|uint32_t(b);}

// Local, transient numeric model. Zero is the score for an unseen pair.
// One flat array per view, with open addressing. Persistence is only for this build.
struct Sparse {
    struct Entry {uint64_t tag=0; int points=0;int unused=0;};
    vector<Entry> data;
    size_t mask;
    int get(uint64_t k)const{
        size_t i=mix(k)&mask;
        for(;;i=(i+1)&mask) {
            auto e=data[i];
            if(e.tag==k)return e.points;
            if(!e.tag)return 0;
        }
    }
    void load(ifstream& f) {
        uint64_t n=0;
        f.read((char*)&n,8);
        check(f.good()&&n<50000000,"bad training file");
        size_t len=4;
        while(len<n*1.55)len*=2;
        data.assign(len,Entry());
        mask=len-1;
        for(size_t j=0;j<n;j++){
            uint64_t tag=0;
            int32_t points=0;
            f.read((char*)&tag,8);
            f.read((char*)&points,4);
            size_t i=mix(tag)&mask;
            while (data[i].tag)i=(i+1)&mask;
            data[i]={tag,points,0};
        }
        check(f.good(),"short model");
    }
};
struct Language {
    vector<Form> dict;
    array<Sparse,VIEWS> model;
    Language(const string& dir):dict(vocabulary(dir)){
        ifstream f(dir+"/language.bin",ios::binary);
        check(f.good(),"model file absent");
        for (auto& v:model)v.load(f);
    }
    int edge(int x,int y)const{
        int z=0;
        for (int j=0;j<VIEWS;j++) {
            auto k=key(dict[x].code[LEFT[j]],dict[y].code[RIGHT[j]]);
            z+=model[j].get(k)*WEIGHTS[j];
        }
        return z;
    }
};

template<typename G> inline int score(int joins,G gap) {
    check(joins>=3,"short score");
    int a=0,b=0,last=0,previous=0,total=0,worst=100000;
    for (int i=0;i<joins;i++) {
        int q=gap(i);
        total+=q;
        if(q>a){b=a;a=q;}else if(q>b)b=q;
        if(i>=2)worst=min(worst,previous+last+q);
        previous=last;
        last=q;
    }
    return total-a-b+worst;
}
} // namespace reading
