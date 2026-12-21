// Enumerate all matching pairs without comparing every occurrence with every other.
// Every equal tuple maps to one bucket. Buckets with collisions still require all
// words to be checked. See align_null.py for the slow reference implementation.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>
using Sizes = std::array<long long, 8>;
using Keys = std::vector<int>;
struct Start {
  int work;
  const Keys* words;
  int i;
};
struct Group {
  uint64_t original;
  std::vector<Start> positions;
  int next;
  uint64_t equivalent;
};
using Pair = std::pair<std::string,std::string>;

static uint64_t code(const Keys& w,int i,int n) {
  uint64_t x=0;
  for(int t=0;t<n;++t)x=(x<<8)|uint64_t(w[i+t]);
  return x;
}
static std::vector<Group> build(const std::vector<int>& works,
                                const std::vector<Keys>& seq,int n) {
  std::vector<std::pair<uint64_t,Start>> indexed;
  for (int k=0;k<int(seq.size());++k) {
    const auto& w=seq[k];
    for(int i=0;i+n<=int(w.size());++i)
      indexed.push_back({code(w,i,n),Start{works[k],&w,i}});
  }
  std::sort(indexed.begin(),indexed.end(),[](const auto& a,const auto& b){return a.first<b.first;});
  std::vector<Group> out;
  for (auto& entry:indexed) {
    if(out.empty()||out.back().original!=entry.first)
      out.push_back({entry.first,{},-1,0});
    out.back().positions.push_back(entry.second);
  }
  return out;
}
struct Test {
  int n,x,y;
  const Keys &bags;
  const Keys &value;
  std::set<Pair> distinct[2];
  long long count[2]={0,0};
  int longest[2]={0,0};
  Test(int width,int first,int second,const Keys& classes,const Keys& key)
      : n(width),x(first),y(second),bags(classes),value(key) {}
  void align(const Group& u,const Group& v) {
    const auto& a=u.positions.front();
    const auto& b=v.positions.front();
    int start=0;
    for(;start<n;++start) {
      if(bags[(*a.words)[a.i+start]]!=bags[(*b.words)[b.i+start]])break;
    }
    if(start==n)return;
    for (const auto& i:u.positions) for(const auto& j:v.positions) {
      if(i.work==j.work)continue;
      const auto& p=*i.words;
      const auto& q=*j.words;
      int left=0;
      // Use the earliest min-width subwindow containing the first genuine
      // substitution to represent each longer window exactly once.
      if(start==n-1)while(i.i>left && j.i>left &&
             bags[p[i.i-left-1]]==bags[q[j.i-left-1]])++left;
      bool literal=false,two=false,ab=false;
      int first=-1;
      int limit=std::min(p.size()-i.i,q.size()-j.i);
      for(int r=0;r<limit;++r) {
        int z=p[i.i+r],w=q[j.i+r];
        int score=value[z];
        if(score!=value[w])break;
        if(z==w)literal=true;
        if(bags[z]!=bags[w]) {
          if(first<0)first=score;
          if(first!=score)two=true;
          if((z==x&&w==y)||(z==y&&w==x))ab=true;
        }
        if(r+1<n||!two)continue;
        bool anchor=literal;
        for(int g=0;g<=left;++g) {
          if(g>0&&p[i.i-g]==q[j.i-g])anchor=true;
          if(!anchor)continue;
          int length=r+1+g;
          std::string lstr(p.begin()+i.i-g,p.begin()+i.i+r+1);
          std::string rstr(q.begin()+j.i-g,q.begin()+j.i+r+1);
          if(rstr<lstr)std::swap(lstr,rstr);
          for(int h=0;h<=int(ab);++h) {
            distinct[h].insert({lstr,rstr});
            count[h]+=1;
            longest[h]=std::max(longest[h],length);
          }
        }
      }
    }
  }
  Sizes metrics()const {
    return {count[0]>0,static_cast<long long>(distinct[0].size()),count[0],longest[0],
            count[1]>0,static_cast<long long>(distinct[1].size()),count[1],longest[1]};
  }
};

int main(){
  std::ios::sync_with_stdio(false);
  std::cin.tie(nullptr);
  int n,k,x,y,seqs,trials;
  if(!(std::cin>>n>>k>>x>>y>>seqs>>trials)||n>7||k>255||k<=0)return 2;
  Keys classes(k);
  for(auto& a:classes)std::cin>>a;
  std::vector<Keys> seq(seqs);
  Keys works(seqs);
  for(int t=0;t<seqs;++t){
    int length;
    std::cin>>works[t]>>length;
    seq[t].resize(length);
    for(auto& a:seq[t]){
      std::cin>>a;
      if(a<0||a>=k)return 3;
    }
  }
  std::vector<Group> pool=build(works,seq,n);
  unsigned cap=1;
  while(cap<2*pool.size())cap*=2;
  std::vector<int> head(cap,-1),stamp(cap,-1);
  Keys value(k);
  std::vector<int> previous(65536);
  for(int step=0;step<trials;++step){
    for(auto& a:value)if(!(std::cin>>a)||a<0||a>=65536)return 4;
    for(int i=k-1;i>=0;--i)previous[value[i]]=i;
    int alias[256]={0};
    for(int i=0;i<k;++i)alias[i]=previous[value[i]];
    Test check(n,x,y,classes,value);
    for(int i=0;i<int(pool.size());++i){
      auto& curr=pool[i];
      uint64_t w=curr.original,z=0;
      for(int s=0;s<n;++s){
        z=(z<<8)|uint64_t(alias[w&255U]);
        w>>=8;
      }
      curr.equivalent=z;
      unsigned bucket=((z*UINT64_C(11400714819323198485))>>32)&(cap-1);
      int prior=stamp[bucket]==step?head[bucket]:-1;
      curr.next=prior;
      while(prior>=0){
        const auto& prev=pool[prior];
        if(prev.equivalent==z)check.align(prev,curr);
        prior=prev.next;
      }
      stamp[bucket]=step;
      head[bucket]=i;
    }
    for(auto v:check.metrics())std::cout<<v<<" ";
    std::cout<<"\n";
  }
}
