// Locate roughly circular bands of ink, including unruled writing.
// c++ -std=c++17 -O3 ring_seek.cpp -o ring_seek
// ring_seek inba41.pdf.gray [further files...] > scores.csv
// Uses only reduced raster data made by ring_pages.py, no recognized text.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

constexpr double TAU=6.283185307179586;
constexpr int L=400, margin=40, SZ=L*L;
int W,H,integral[SZ], sm[SZ];
float gx[SZ],gy[SZ];
int sq(int j){return j*j;}
inline int area(int i,int h){
    int n=-h*L-h, k=2*h+1;
    const int *p=integral+i+n;
    return p[0]+p[k*L+k]-p[k]-p[k*L];
}
inline int at(int x,int y){return (y+margin)*L+x+margin;}
void prepare(const vector<unsigned char>& a){
    int hist[256]{};
    for(int v:a)hist[v]++;
    int bg=255,c=0;
    for(;bg>0;--bg)if((c+=hist[bg])*10>W*H*3)break;
    fill(integral,integral+SZ,0);
    for(int y=0;y<H;y++){
        int s=0;
        for(int x=0;x<W;x++){
            int j=at(x+1,y+1);
            s+=max(0,bg-13-int(a[y*W+x]));
            integral[j]=integral[j-L]+s;
        }
        for(int x=W;x<L-margin-1;x++){
            int j=at(x+1,y+1);
            integral[j]=integral[j-L]+s;
        }
    }
    for(int y=H;y<L-margin-1;y++)
        copy_n(integral+(y+margin)*L,L,integral+(y+margin+1)*L);
    for(int y=-4;y<H+4;y++)for(int x=-4;x<W+4;x++){
        int j=at(x,y);sm[j]=area(j,2);
    }
    for(int y=-2;y<H+2;y++)for(int x=-2;x<W+2;x++){
        int j=at(x,y);gx[j]=float(sm[j+2]-sm[j-2])/25;gy[j]=float(sm[j+2*L]-sm[j-2*L])/25;
    }
}

struct Candidate{
    int x,y,r;
    float score=-1000,rough=-1000,dir=0,coverage=0,excess=0,strength=0;
};
struct Sample{int i,b,a;};
int offset(double cs,double sn,double r){
    return int(lround(sn*r))*L+int(lround(cs*r));
}

vector<Candidate> rough(){
    vector<Candidate> found;
    // A coarse annular projection on overlapping square neighborhoods.
    for(int r=22;r<min(W,H)/2-2;r+=max(3,r/16)){
        constexpr int K=20;
        int h=max(2,int(round(r*0.061))),step=max(4,r/15);
        int den=sq(2*h+1);
        double delta=min(25.,max(7.,r*0.19));
        Sample spots[K];
        for(int n=0;n<K;n++){
            double u=TAU*(n*7%K)/K;
            spots[n]={offset(cos(u),sin(u),r),offset(cos(u),sin(u),r-delta),offset(cos(u),sin(u),r+delta)};
        }
        Candidate q[5]{};
        for(int y=r+1;y<H-r;y+=step)for(int x=r+1;x<W-r;x+=step){
            int j=at(x,y),pos=0,score=0,hit=0;
            for(auto a:spots){
                int s=area(j+a.i,h);
                const int lo=area(j+a.b,h), hi=area(j+a.a,h);
                int diff=2*s-hi-lo;
                int value=min(64*den,max(-30*den,diff));
                score+=value;
                pos+=s>=6*den;
                hit+=diff>=6*den;
            }
            float z=score/float(den*K)+float(pos+hit*2)*0.7f;
            if(pos<11||hit<8||z<=q[4].rough)continue;
            // Keep several different centres at each scale.
            int cell=4;
            for(int i=0;i<5;i++)if(sq(q[i].x-x)+sq(q[i].y-y)<sq(max(6,r/4))){cell=i;break;}
            if(z<=q[cell].rough)continue;
            q[cell]={x,y,r,0,z};
            for(int k=cell;k>=1&&q[k].rough>q[k-1].rough;k--)swap(q[k],q[k-1]);
        }
        for(auto a:q)if(a.rough>0)found.push_back(a);
    }
    stable_sort(found.begin(),found.end(),[](auto a,auto b){return a.rough>b.rough;});
    return found;
}
void precise(Candidate &a){
    const int x=a.x,y=a.y,r=a.r;
    if(min({x,y,W-1-x,H-1-y})<r-1){a.score=-1000;return;}
    const int j=at(x,y),h=max(2,int(round(r*0.056)));
    const float den=sq(2*h+1);
    double gap=min(24.,max(7.,r*.19));
    constexpr int K=72;
    double cover=0,excess=0,strength=0,alignment=0;
    // Tangential text has predominant radial gradients. Aggregate by sector
    // to avoid rewarding a single horizontal or vertical stroke.
    for(int n=0;n<K;n++){
        double theta=n*TAU/K,cs=cos(theta),sn=sin(theta);
        double s=area(j+offset(cs,sn,r),h)/den;
        double left=area(j+offset(cs,sn,r-gap),h)/den;
        double right=area(j+offset(cs,sn,r+gap),h)/den;
        double d=s-0.5*(left+right);
        excess+=clamp(d,-18.,29.);
        cover+=(d>3&&s>6);
        strength+=min(1.,s/15.);
        double u=0,v=0;
        for(int m=-h-2;m<=h+2;m+=2){
            int row=int(lround(sn*(r+m))),col=int(lround(cs*(r+m)));
            if(min({x+col,y+row,W-x-col-1,H-y-row-1})<0)continue;
            int k=j+row*L+col;
            double dx=gx[k],dy=gy[k];
            double g=cs*dx+sn*dy;
            u+=2*g*g-dx*dx-dy*dy;v+=dx*dx+dy*dy;
        }
        alignment+=u/(v+190.);
    }
    a.excess=excess/K;a.coverage=cover/K;a.dir=alignment/K;a.strength=strength/K;
    a.score=0.58f*a.excess+27.f*a.coverage+10.f*a.strength+29.f*a.dir;
}
vector<Candidate> score(){
    auto c=rough();vector<Candidate> choices,top;
    for(auto a:c){
        bool close=false;
        for(auto b:choices)if(abs(a.r-b.r)<6&&sq(a.x-b.x)+sq(a.y-b.y)<64)close=true;
        if(close)continue;
        choices.push_back(a);
        if(choices.size()==16)break;
    }
    for(auto &a:choices){
        auto initial=a;
        a.score=-1000;
        for(int dy:{-2,0,2})for(int dx:{-2,0,2})for(int dr:{-2,0,2}){
            Candidate b=initial;b.x+=dx;b.y+=dy;b.r+=dr;
            precise(b);if(b.score>a.score)a=b;
        }
    }
    stable_sort(choices.begin(),choices.end(),[](auto a,auto b){return a.score>b.score;});
    for(auto a:choices){
        bool close=false;
        for(auto b:top)if(sq(a.x-b.x)+sq(a.y-b.y)<sq(min(a.r,b.r)/2))close=true;
        if(!close)top.push_back(a);
        if(top.size()==3)break;
    }
    if(top.empty())top.push_back(Candidate{0,0,0});
    return top;
}
unsigned int little(ifstream &f,int n){
    unsigned int x=0;
    for(int i=0;i<n;i++){int t=f.get(); if(t<0)throw runtime_error("short cache");x|=unsigned(t)<<(8*i);}
    return x;
}
int main(int argc,char **argv){
    cout<<"file,page,width,height,pick,x,y,r,score,rough,align,coverage,excess,strength"<<endl;
    cout<<fixed<<setprecision(5);
    for(int j=1;j<argc;j++){
        string name=argv[j];ifstream f(name,ios::binary);
        name=name.substr(name.find_last_of("/")+1);name=name.substr(0,name.rfind(".gray"));
        int count=little(f,4);
        if(count<1||count>5000)throw runtime_error("invalid count");
        for(int p=1;p<=count;p++){
            W=little(f,2);H=little(f,2);
            if(min(W,H)<30||max(W,H)>320)throw runtime_error("invalid dimensions");
            vector<unsigned char> a(W*H);
            if(!f.read((char*)a.data(),a.size()))throw runtime_error("short image");
            prepare(a);int q=0;
            for(auto b:score())cout<<name<<","<<p<<","<<W<<","<<H<<","<<++q<<","<<b.x<<","<<b.y<<","<<b.r<<","<<b.score<<","<<b.rough<<","<<b.dir<<","<<b.coverage<<","<<b.excess<<","<<b.strength<<"\n";
        }
        cout.flush();
    }
}
