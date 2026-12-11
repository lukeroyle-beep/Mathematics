// A398769, mixed alphabet, forward exact search. C++17 + GMP.
// Build: g++ -O3 -std=c++17 mixed_front.cpp -lgmpxx -lgmp -o front
// Usage: ./front 1 43    or ./front control
#include <gmpxx.h>
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;
using Big=mpz_class;
using Wide=__uint128_t;
using Counts=array<int,5>; // slots for 1,3,5,7,9
static Big powz(int b,int r){ Big z; mpz_ui_pow_ui(z.get_mpz_t(),b,r);return z; }
static Big posmod(const Big& x,const Big& m){Big z;mpz_mod(z.get_mpz_t(),x.get_mpz_t(),m.get_mpz_t());return z;}
static Big inv(const Big& x,const Big& m){Big z;if(!mpz_invert(z.get_mpz_t(),x.get_mpz_t(),m.get_mpz_t()))throw logic_error("no inverse");return z;}
template<class I> I convert(const Big& x){
  if constexpr(is_same_v<I,Big>)return x;
  else {if(x<0||mpz_sizeinbase(x.get_mpz_t(),2)>128)throw overflow_error("integer width");
    Wide z=0;mpz_export(&z,nullptr,1,sizeof(z),0,0,x.get_mpz_t());return z;}
}
int residue(Wide n,int m){return n%m;}
int residue(const Big& n,int m){return mpz_fdiv_ui(n.get_mpz_t(),m);}
struct Totals {uint64_t bags=0,eligible=0,hits=0,probes=0;} tally;
static int start;
static int lastDigits[10000][4]; // invalid 4-digit blocks have first slot -1
static void prepare(){
 for(int i=0;i<10000;i++){
   int x=i;
   for(int j=0;j<4;j++){lastDigits[i][j]=x%10+start; x/=10;}
   if(*max_element(lastDigits[i],lastDigits[i]+4)>4)lastDigits[i][0]=-1;
 }
}
template<class I> struct Engine {
 Counts remaining;
 int t;
 I mod,cap,remove[50][5];
 void search(int p,I u){
   if(p<t){
     if(++tally.probes==0)throw overflow_error("probe count");
     if(u>cap)return;
     Counts check=remaining;
     int j=t;
     for(;j>=4;j-=4){
       int h=residue(u,10000);
       const int *ds=lastDigits[h];
       if(ds[0]<0)return;
       for(int q=0;q<4;q++)if(--check[ds[q]]<0)return;
       u/=10000;
     }
     for(;j>0;j--){
       int v=residue(u,10)+start;
       if(v>4||--check[v]<0)return;
       u/=10;
     }
     if(u!=0)throw logic_error("tail too wide");
     tally.hits++;
     return;
   }
   for(int h=start;h<=4;h++)if(remaining[h]){
     remaining[h]--;
     I v=u;
     if(v<remove[p][h]){v=mod-remove[p][h];v+=u;}
     else v-=remove[p][h];
     search(p-1,v);
     remaining[h]++;
   }
 }
 void run(Counts rem,int len,const Big& M,const Big& target){
   remaining=rem;mod=convert<I>(M);t=0;
   Big limit=0;
   while(t<len && 10*limit+4-start<M){limit=10*limit+4-start;t++;}
   cap=convert<I>(limit);
   for(int p=t;p<len;p++)for(int h=start;h<=4;h++)remove[p][h]=convert<I>(posmod((h-start)*powz(10,p),M));
   search(len-1,convert<I>(target));
 }
};
static void bag(Counts a){
 ++tally.bags;
 int L=0,S=0; Big P=1;
 for(int i=0;i<5;i++){L+=a[i];S+=(2*i+1)*a[i];P*=powz(2*i+1,a[i]);}
 if((a[1]||a[4]) && S%9!=0)return;
 Big M=P*S;
 int k=0;while(M%5==0){M/=5;k++;}
 // Extend the unique odd decimal suffix one place at a time.
 Big r=0;
 for(int j=0;j<min(k,L);j++){
   int h=0;
   for(;h<5;h++)if((r+(2*h+1)*powz(10,j))%powz(5,j+1)==0)break;
   if(h==5)throw logic_error("bad suffix");
   if(--a[h]<0)return;
   r+=(2*h+1)*powz(10,j);
 }
 ++tally.eligible;
 if(k>=L){++tally.probes;if(r%(P*S)==0)tally.hits++;return;}
 // The remaining word is (2*start+1)*repunit + 2*X. Each digit h of
 // X in 0..4-start maps to the odd digit 2*(h+start)+1, including zeroes.
 int len=L-k;
 Big place=powz(10,k);
 Big fixed=place*(2*start+1)*((powz(10,len)-1)/9)+r;
 Big target=posmod(-fixed*inv(2*place,M),M);
 if(mpz_sizeinbase(M.get_mpz_t(),2)<=128)Engine<Wide>().run(a,len,M,target);
 else Engine<Big>().run(a,len,M,target);
}
static void enumerate(int L){
 tally={};
 for(int b=0;b<=L;b++)for(int c=0;c<=L-b;c++)for(int d=0;d<=L-b-c;d++)
   for(int u=0;u<=(start?0:L-b-c-d);u++)bag({u,L-b-c-d-u,b,c,d});
 cout<<L<<","<<tally.bags<<","<<tally.eligible<<","<<tally.probes<<","<<tally.hits<<endl;
}
int main(int argc,char** argv){
 cout<<"digits,bags,eligible,probes,hits"<<endl;
 if(argc==2&&string(argv[1])=="control"){
   start=0;prepare();
   for(int n=1;n<=9;n+=2)enumerate(n);
   tally={};bag({21,2,0,0,0});cout<<"23,"<<tally.bags<<","<<tally.eligible<<","<<tally.probes<<","<<tally.hits<<endl;
   return tally.hits==10?0:1;
 }
 if(argc!=3)return 2;
 int first=stoi(argv[1]),last=stoi(argv[2]);if(first<1||first%2==0||last<first||last>49)return 2;
 start=1;prepare();for(int L=first;L<=last;L+=2)enumerate(L);
}
