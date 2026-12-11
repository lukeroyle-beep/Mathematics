// Standalone C++17 exhaustive search of the S=1125 compositions described below.
// Compile with g++ -O3 -std=c++17 verify.cpp -o verify && ./verify
// Decimal digits run from least significant (position 0) to most significant.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using U = uint64_t;
using I = uint32_t;
constexpr U M = 450283905890997363ULL; // 3^37
constexpr U modadd(U x, U y) { U z=x+y; return z<M ? z : z-M; }
constexpr U modneg(U x) { return x ? M-x : 0; }
U choose(int n,int k) {
    U r=1;
    for(int i=1;i<=k;i++) r=r*(n-i+1)/i;
    return r;
}
// Verify n % (digit_product * digit_sum) == 0 by successive exact long divisions.
bool exact(string s) {
    auto divide = [&](int d) {
        int r=0;
        for(char &c:s) {
            r=r*10+(c-'0');
            c='0'+r/d;
            r%=d;
        }
        return r==0;
    };
    string digits=s;
    int sum=0;
    for(char c:digits) sum+=c-'0';
    if(!divide(sum)) return false;
    for(char c:digits) if(!divide(c-'0')) return false;
    return true;
}
// Hash collisions are resolved by linked chains and full residue comparisons.
// The extra bitset is only a negative filter. Every inserted key sets its bit.
struct Entry { U key; I positions,prev; };
struct Table {
    vector<Entry> entries;
    vector<I> head;
    vector<U> present;
    I mask;
    explicit Table(U count) {
        I size=16;
        while(size<count) size*=2;
        head.resize(size);
        mask=size-1;
        present.resize(size/2); // 32 bits per bucket
        entries.reserve(count+1);
        entries.push_back({0,0,0});
    }
    void insert(U key,I positions) {
        I b=key&mask;
        present[b>>1] |= U(1)<<(key>>32 & 63);
        entries.push_back({key,positions,head[b]});
        head[b]=entries.size()-1;
    }
    template<class F> void lookup(U key,F fn) const {
        I b=key&mask;
        if(!(present[b>>1] & (U(1)<<(key>>32 & 63)))) return;
        for(I j=head[b];j;j=entries[j].prev)
            if(entries[j].key==key) fn(entries[j].positions);
    }
};
// Enumerate sorted index combinations in [lo,hi), contributing their modular sums.
// An index is less than 512 and at most four indices are packed into a 64-bit word.
template<int k,class F>
void combinations(const vector<U>& delta,int lo,int hi,U sum,U packed,const F& emit) {
    if constexpr(k==0) emit(sum,packed);
    else for(int j=lo;j<=hi-k;j++)
        combinations<k-1>(delta,j+1,hi,modadd(sum,delta[j]),(packed<<9)|j,emit);
}
template<int k> void run(int L) {
    auto start=chrono::steady_clock::now();
    int b=(373-L)/2, a=L-b-2;
    assert(3*a+9*b+5+7==1125 && a>0 && b>0 && a+2*b+2>=37);
    const int n=L-4;
    assert(k==min(a,b)-1 && n<512);
    const char common=a>b?'3':'9', rare=a>b?'9':'3';
    string base=string(n,common)+"9375";
    U r=0;
    for(char c:base) r=(10*r+(c-'0'))%M;
    vector<U> delta(n);
    U power=10000;
    for(U &d:delta) {
        d=6*power%M;
        if(rare=='3') d=modneg(d);
        power=10*power%M;
    }
    constexpr int left=k/2,right=k-left;
    Table table(choose(n-right,left));
    U covered=0, probes=0, hits=0, solutions=0;
    auto check=[&](U low,U high) {
        string s=base;
        auto unpack=[&](U w,int count){
            for(int i=0;i<count;i++,w>>=9) {
                char &c=s.at(n-1-(w&511));
                assert(c==common);
                c=rare;
            }
        };
        unpack(low,left);
        unpack(high,right);
        U val=0;
        for(char c:s) val=(10*val+(c-'0'))%M;
        assert(!val && count(s.begin(),s.end(),'3')==a && count(s.begin(),s.end(),'9')==b);
        hits++;
        bool ok=exact(s);
        solutions+=ok;
        cout<<"match "<<s<<" original_predicate="<<ok<<endl;
    };
    if constexpr(k==0) {
        covered=probes=1;
        if(r==0) check(0,0);
    } else {
        if constexpr(left==0) table.insert(0,0);
        // Split each sorted k-subset after its first left indices. As p, the
        // smallest right index, increases, insert just those left subsets ending
        // at p-1. All stored left subsets have indices strictly smaller than p.
        for(int p=left;p<=n-right;p++) {
            if constexpr(left>0)
                combinations<left-1>(delta,0,p-1,delta[p-1],p-1,
                    [&](U val,U packed){ table.insert(val,I(packed)); });
            assert(table.entries.size()-1==choose(p,left));
            U before=probes;
            combinations<right-1>(delta,p+1,n,modadd(r,delta[p]),p,
                [&](U val,U packed){
                    probes++;
                    table.lookup(modneg(val),[&](I indices){check(indices,packed);});
                });
            assert(probes-before==choose(n-p-1,right-1));
            covered+=(probes-before)*(table.entries.size()-1);
        }
    }
    assert(covered==choose(n,k) && probes==choose(n-left,right));
    double sec=chrono::duration<double>(chrono::steady_clock::now()-start).count();
    cout<<L<<" "<<a<<" "<<b<<" "<<k<<" "<<covered<<" "<<probes<<" "<<hits<<" "<<solutions
        <<" "<<fixed<<setprecision(5)<<sec<<endl;
}
int main() {
    U m=1;
    for(int i=0;i<37;i++) m*=3;
    assert(m==M && exact("135") && !exact("137")); // 135 = (1*3*5)*(1+3+5)
    cout<<"S=1125  one 5 and one 7  suffix=9375  modulus="<<M<<" (3^37)"<<endl;
    cout<<"L threes nines free_minority combinations probes modular_hits exact_solutions seconds"<<endl;
    run<1>(127); run<4>(129); run<7>(131);
    run<6>(359); run<5>(361); run<4>(363); run<3>(365);
    run<2>(367); run<1>(369); run<0>(371);
    run<7>(357);
}
