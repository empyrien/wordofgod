// Prefix choice repeated under different integer assignments.
// The caller checks each ordinary-table result against the Python reader.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
#include <stdexcept>
using I = std::int32_t;
void read(I* p, size_t n) {
    if (!std::cin.read(reinterpret_cast<char*>(p), sizeof(I) * n))
        throw std::runtime_error("missing input");
}
int main() {
    I header[5];
    read(header,5);
    I n=header[0], v=header[1], draws=header[2], gap=header[3], len=header[4];
    if (n<10 || n>2000000 || v<1 || v>n || draws<1 || draws>4096 ||
        gap<1 || gap>n || len<2 || len>n) return 1;
    std::vector<I> word(n),same(n),table(v),ans(len);
    read(word.data(),n);
    read(same.data(),n);
    for (auto a:word) if (a<0 || a>=v) return 1;
    std::vector<I> nums,last,first,counts;
    for (I r=0; r<draws; ++r) {
        read(table.data(),v);
        I kmax=*std::max_element(table.begin(),table.end());
        if (kmax>500000 || *std::min_element(table.begin(),table.end())<0) return 1;
        last.assign(kmax+1,-gap);
        first.assign(kmax+1,n);
        counts.assign(kmax+1,0);
        I top=-1;
        for(I j=0; j<n/4-1; ++j) {
            if(!same[j])continue;
            const I z=table[word[j]];
            if (last[z]>j-gap)continue;
            last[z]=j;
            ++counts[z];
            first[z]=std::min(first[z],j);
            if(top<0 || counts[z]>counts[top] ||
               (counts[z]==counts[top] && first[z]<first[top]))top=z;
        }
        I q=0;
        for(I j=n/4; j+1<n && q<len; ) {
            if(same[j] && table[word[j]]==top) {
                ans[q++]=j;
                j+=gap;
            } else ++j;
        }
        if (q<len)std::fill(ans.begin(),ans.end(),-1);
        std::cout.write(reinterpret_cast<const char*>(ans.data()),ans.size()*sizeof(I));
    }
}
