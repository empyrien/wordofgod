#pragma once
#include "order.hpp"
#include <map>

namespace reading {
// Optional alternative numerical streams for selected source records only.
// The bank of destination words and its ranking model are never altered.
using Changes=map<string,vector<int>>;
inline Changes overrides(const char* path){
    Changes out;
    if(!path)return out;
    ifstream f(path);
    check(f.good(),"cannot read variant file");
    string row;
    while(getline(f,row)){
        istringstream s(row);
        string pin;
        int n,v;
        s>>pin>>n;
        check(n>0&&out.count(pin)==0,"bad replacement");
        auto& z=out[pin];
        while(s>>v)z.push_back(v);
        check(s.eof()&&int(z.size())==n,"bad replacement length");
    }
    check(!out.empty(),"no source changes");
    return out;
}
}
