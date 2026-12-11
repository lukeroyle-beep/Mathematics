// Independent full-divisor search for {3,9}, L<=101.
// g++ -std=c++17 -O3 nine101.cpp -o nine101 -lgmpxx -lgmp
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
#include <gmpxx.h>
using namespace std;
using Z=mpz_class;
using U=uint64_t;
static_assert(sizeof(unsigned long)>=8);
#ifdef COMPLEMENT
constexpr bool complement=true;
#else
constexpr bool complement=false;
#endif
constexpr unsigned HASH=23;
constexpr unsigned SHIFT=64-HASH;
constexpr U PAD=128;
constexpr unsigned TIGHT=complement?29:27;
const Z scale=Z(1)<<64;
int L,b,k,h,p,ones,idx[102];
Z pow10[102],R[102],Q,D;
U target,hi,coeff[102];
uint64_t found=0, comparisons=0, hits=0, trees=0, states=0;
int head[1<<HASH];bool ctl=false;
struct Entry {U key,mask;int count,next;};
vector<Entry> rows;
void require(bool x) {if(!x){cerr<<"invariant failure "<<L<<" "<<b<<endl;exit(1);}}
U scaled(Z x,bool round_up=false){
    x%=D;if(x<0)x+=D;
    x*=scale; if (round_up) x+=D-1; x/=D; return x.get_ui();
}
void check(U a,U c,int needed) {
    ++comparisons;
    Z x=0;
    for(int i=0;i<p;++i)
        if(i<h?((a>>i)&1):((c>>(i-h))&1))x+=pow10[idx[i]];
    Z z=(Q-x)%D; if(z<0)z+=D;
    if(z>R[k])return;
    ++found;
    Z middle=z;
    for(int t=0;t<k;++t){
        auto digit=mpz_fdiv_ui(middle.get_mpz_t(),10);
        if(digit>1)return;
        needed-=int(digit);middle/=10;
    }
    if(needed)return;
    Z m=R[L]+2*(x+z); if(complement)m=4*R[L]-m;
    require(m%D==0);
    string digits=m.get_str();require(int(digits.size())==L&&count(digits.begin(),digits.end(),'3')==b);
    if(!ctl) {
        Z n=m*3,s=0,prod=1;
        for(char a:n.get_str()){
            int d=a-'0';require(d==3||d==9);s+=d;prod*=d;
        }
        require(n%(prod*s)==0);
        cout<<"real hit "<<n<<endl;
    }
    ++hits;
}
void walk(int i,int end,int used,U bits,U key,bool left){
    if(used>ones||i-used>L-ones)return;
    if(i<end) {
        walk(i+1,end,used,bits,key,left);
        walk(i+1,end,used+1,bits|(U(1)<<i),key+coeff[(left?0:h)+i],left);
        return;
    }
    ++states;
    if(left){
        auto bucket=key>>SHIFT;
        rows.push_back({key,bits,used,head[bucket]});head[bucket]=int(rows.size()-1);return;
    }
    // key+r approximates (Q-X_high)/D * 2^64 modulo 2^64.
    // Up to 102 scaled terms, each rounded down (resp. up) by <1.
    // PAD=128 covers the aggregate error, including at the wrap boundary.
    // Floor interval [-key-PAD, hi-key], ceil interval [-key,hi+PAD-key].
    U loidx=U(-key-(complement?0:PAD))>>SHIFT, hiidx=U(hi+(complement?PAD:0)-key)>>SHIFT;
    for(U bucket=loidx;;bucket=(bucket+1)% (1U<<HASH)) {
        for(int z=head[bucket];z>=0;z=rows[z].next){
            const Entry& e=rows[z];
            int needed=ones-used-e.count;
            if(needed<0||needed>k)continue;
            U r=key+e.key;
            if(complement ? (r<=hi+PAD) : (r<=hi||r>=U(0)-PAD))check(e.mask,bits,needed);
        }
        if(bucket==hiidx)break;
    }
}
void search(){
    require(D>0&&D%2==1);
    // m = R_L + 2X with a length-L binary-digit decimal X.
    // Solve X=Q modulo D. Low k positions have width R_k < D.
    // Alternatively m=3R_L-2X, where X counts the L-b ones, using
    // interleaved high groups, different k, and upward rounding.
    ones=complement?L-b:b;
    Q=-R[L];if(complement)Q=3*R[L]; Q%=D;if(Q<0)Q+=D;
    if(Q%2!=0) Q+=D;
    Q/=2;
    k=0; while(k<L&&(R[k+1]<<TIGHT)<D)++k;
    p=L-k; h=p/2;require(h<63&&p-h<63);
    hi=scaled(R[k]);target=scaled(Q,complement);
    require(hi+PAD<(U(1)<<SHIFT));
    for(int j=0;j<p;++j){
        idx[j]=k+(complement?(j<h ? 2*j+1 : 2*(j-h)):j);
        require(idx[j]>=k&&idx[j]<L);
        coeff[j]=scaled(-pow10[idx[j]],complement);
    }
    for(const Entry& e:rows) head[e.key>>SHIFT]=-1;
    rows.clear();
    walk(0,h,0,0,0,true); walk(0,p-h,0,0,target,false);++trees;
}
int main(int argc,char**argv){
    fill(begin(head),end(head),-1);
    cout << (complement?"interleaved complement, ceil 29":"adjacent groups, floor 27")<<endl;
    pow10[0]=1;for(int i=1;i<=101;++i){pow10[i]=10*pow10[i-1];R[i]=R[i-1]*10+1;}
    ctl=true;
    for(int t=1;t<=11;++t)for(int j=0;j<=t;++j)for(int d:{1,3,7,11,17,27,81,99,333,1001}){
        L=t;b=j;D=d; U old=hits,truth=0;
        for(int word=0;word<(1<<L);++word)if(__builtin_popcount(word)==b){
            U rem=0;for(int i=0;i<L;++i)rem=(10*rem+1+2*((word>>i)&1))%d;
            if(!rem)++truth;
        }
        search();require(truth==hits-old);
    }
    for(int t:{23,39,59,75,101})for(int j=0;j<=t;++j){
        // Seed a full-size exact hit including both ends of the low interval.
        // As all length-L odd candidates lie in [R_L,3R_L], a divisor
        // equal to one such word (with j>0) can have no other odd multiple.
        L=t;b=j;
        for(int direction=0;direction<2;++direction) {
            D=R[L]+2*R[b]*pow10[direction?(L-b):0];
            U old=hits; search(); require(hits==old+1);
        }
    }
    cout<<"controls "<<trees<<" hits "<<hits<<endl;
    ctl=false;found=comparisons=hits=trees=states=0;
    int n=argc>1?stoi(argv[1]):101;require(n>0&&n<=101);
    U countcases=0;
    for(L=1;L<=n;++L){
        for(b=0;b<=L;++b){
            ++countcases;
            if(L%2==0||(L+2*b)%((L+b>=2)?9:3)!=0||(L+2*b)%5==0)continue;
            D=L+2*b;for(int i=0;i<L+b;++i)D*=3;
            if(D>R[L]+2*R[b]*pow10[L-b])continue;
            search();
        }
        if(L%2)cout<<"through "<<L<<" count cases "<<countcases<<" searched "<<trees<<" half-states "<<states<<" exact rechecks "<<comparisons<<" in low interval "<<found<<" witnesses "<<hits<<endl;
    }
}
