// Recompute all three maxima for every trial on the complete eligible set.
#include "order.hpp"
#include <limits>

using namespace reading;
struct Best {
    int id=0,s=numeric_limits<int>::min();
    void add(int k,int v) {
        if (v>s) {s=v;id=k;}
    }
};

struct Trial {
    string arm;
    int j;
    array<int,W> order;
    array<Best,3> top;
};
int main(int argc,char** argv) {
    check(argc==3,"paragraphs ROOT WORK");
    string dir=argv[2];
    Language model(argv[1]);
    ifstream in(dir+"/jobs"), orders(dir+"/orders");
    vector<Trial> trials;
    Trial t;
    while(orders>>t.arm>>t.j){
        for(int& i:t.order)orders>>i;
        check(bool(orders),"incomplete permutation");
        trials.push_back(t);
    }
    check(trials.size()==2998 && trials.at(0).arm=="real","wrong trials");
    ofstream actual(dir+"/real.csv"),maxima(dir+"/maxima.csv");
    actual<<"id,score\n";
    int n,rows,total=0;
    while(in>>n>>rows) {
        vector<int>w(n),buf(n*n,numeric_limits<int>::min());
        for(int& x:w)in>>x;
        for(int j=0;j<rows;j++){
            int id,g;
            in>>id>>g;
            check(id==++total && 0<=g && g<=2,"ids");
            array<int,W> steps,pos,seq;
            int stop=0;
            for(int i=0;i<W;i++){
                in>>steps[i];
                stop+=steps[i];
                check(bool(in)&&steps[i]>0 && stop<=n,"bad site");
                pos[i]=stop-1;
            }
            for(auto& e:trials) {
                if(e.arm=="words"){
                    for(int i=0;i<W;i++)seq[i]=pos[e.order[i]];
                }else{
                    int here=-1,a=0;
                    for(int i=0;i<W;i++){
                        int u=e.order[i];
                        if(e.arm=="fixed"){
                            if(i==0||steps[i]==1)u=i;
                            else{
                                while(e.order[a]==0||steps[e.order[a]]==1)++a;
                                u=e.order[a++];
                            }
                        }
                        here+=steps[u];
                        seq[i]=here;
                    }
                    check(here+1==stop,"changed total");
                }
                int s=score(W-1,[&](int i){
                    int x=seq[i],y=seq[i+1];
                    int& v=buf[x*n+y];
                    if(v==numeric_limits<int>::min())v=model.edge(w[x],w[y]);
                    return v;
                });
                e.top[0].add(id,s);
                if(g)e.top[g].add(id,s);
                if(e.j==0)actual<<id<<','<<s<<'\n';
            }
        }
    }
    check(in.eof() && total>0,"bad file");
    maxima<<"trial,j,group,id,score\n";
    for(auto& e:trials)for(int k=0;k<3;k++) {
        check(e.top[k].id,"empty group");
        maxima<<e.arm<<','<<e.j<<','<<k<<','<<e.top[k].id<<','<<e.top[k].s<<'\n';
    }
    cout<<total<<" sites x "<<trials.size()<<" trials\n";
}
