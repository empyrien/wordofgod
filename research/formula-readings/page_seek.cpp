// Minimum unit-cost Levenshtein distance from a whole query to a substring.
// Based on ../witness-additions/within.cpp with free target prefix and suffix.
// Read short one-byte representations via stdin. Return positions only.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <utility>
#include <vector>
using namespace std;
using U=uint64_t;

struct Range{int lo,hi,d,b;};

pair<int,int> align_end(const string& query,const string& text,
                        vector<Range>* ranges=nullptr,bool anchored=false){
    int m=int(query.size()),w=(m+63)/64;
    assert(m);
    vector<U> eq(128*w),pos(w,~U(0)),neg(w);
    for(int i=0;i<m;i++){
        int v=query[i];
        assert(v>=0 && v<128);
        eq[v*w+i/64]|=U(1)<<(i%64);
    }
    U last=U(1)<<((m-1)%64);
    int d=m,at=0;
    pair<int,int> best={m,0};
    for(unsigned char v:text){
        assert(v<128);
        U add=0,cp=U(anchored),cm=0,hp=0,hm=0;
        for(int j=0;j<w;j++){
            U p=pos[j],n=neg[j],a=eq[v*w+j],uv=a|n,t,z;
            bool x=__builtin_add_overflow(a&p,p,&t);
            bool y=__builtin_add_overflow(t,add,&z);
            add=U(x|y);
            U h=(z^p)|a;
            hp=n|~(h|p);
            hm=p&h;
            U sp=(hp<<1)|cp,sm=(hm<<1)|cm;
            cp=hp>>63;cm=hm>>63;
            pos[j]=sm|~(uv|sp);
            neg[j]=sp&uv;
        }
        d+=int(bool(hp&last))-int(bool(hm&last));
        ++at;
        if(d<best.first)best={d,at};
        if(ranges && d*5<=m){
            if(ranges->empty()||ranges->back().hi+1!=at)ranges->push_back({at,at,d,at});
            Range& t=ranges->back();
            t.hi=at;
            if(d<t.d){t.d=d;t.b=at;}
        }
        if(!d&&!ranges)break;
    }
    return best;
}

int main(int argc,char** argv){
    bool every=argc==2&&string(argv[1])=="--ranges";
    if(argc>1&&!every)return 2;
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int count;
    string text;
    while(cin>>text>>count){
        for(int k=0;k<count;k++){
            string q;
            if(!(cin>>q))return 1;
            if(every){
                vector<Range> ranges;
                auto [best,at]=align_end(q,text,&ranges);
                if(ranges.empty())ranges.push_back({0,0,best,at});
                cout<<ranges.size();
                reverse(q.begin(),q.end());
                for(auto t:ranges){
                    int l=max(0,t.b-int(q.size())-t.d);
                    string tail=text.substr(l,t.b-l);
                    reverse(tail.begin(),tail.end());
                    auto [cost,n]=align_end(q,tail,nullptr,true);
                    assert(cost==t.d);
                    cout<<' '<<t.lo<<' '<<t.hi<<' '<<t.d<<' '<<t.b-n<<' '<<t.b;
                }
                cout<<'\n';
                continue;
            }
            auto [d,b]=align_end(q,text);
            int l=max(0,b-int(q.size())-d);
            string tail=text.substr(l,b-l);
            reverse(q.begin(),q.end());reverse(tail.begin(),tail.end());
            auto [cost,n]=align_end(q,tail);
            // The first optimal end forces the last character to be used.
            assert(cost==d);
            cout<<d<<' '<<b-n<<' '<<b<<'\n';
        }
        cout.flush();
    }
}
