// Independent A398769 quotient audit. No digit offset conversion of the number.
// Build: g++ -O3 -std=c++17 mixed_quotients.cpp -lgmpxx -lgmp -o back
// Usage: ./back 1 45    or ./back control
#include <gmpxx.h>
#include <array>
#include <cassert>
#include <algorithm>
#include <string>
#include <iostream>
#include <stdexcept>
using namespace std;
using Count=array<int,10>;
using Z=mpz_class;
using U=__uint128_t;
U toU(const Z& x){
 if(x<0||mpz_sizeinbase(x.get_mpz_t(),2)>128)throw overflow_error("quotient");
 U v=0;mpz_export(&v,nullptr,1,sizeof(U),0,0,x.get_mpz_t());return v;
}
Z toZ(U x){Z y;mpz_import(y.get_mpz_t(),1,1,sizeof(U),0,0,&x);return y;}
Z remainder0(const Z& a,const Z& m){Z r;mpz_mod(r.get_mpz_t(),a.get_mpz_t(),m.get_mpz_t());return r;}
int low(const Z& a){return mpz_fdiv_ui(a.get_mpz_t(),10000);}
Z ten[51];
int alphabet;
bool ok[10000];
unsigned long long bags,eligible,leaves,exact,hits;
struct Verifier {
 Count original,left;
 int L;
 Z D,A;
 U width,period,step[50][10];
 int corr,carry[50][10];
 void check(const Z& x){
   if(++exact==0)throw overflow_error("check count");
   string s=x.get_str();
   if(s.size()!=size_t(L))return;
   Count c={};Z product=1;unsigned sum=0;
   for(char d:s){int v=d-'0';c[v]++;product*=v;sum+=v;}
   if(c==original&&x%(product*sum)==0)hits++;
 }
 // u is the least nonnegative representative of q-A modulo period.
 // z is the next four decimal digits for this representative, including
 // the effect of period wrap. If they are admissible, recheck n from scratch.
 void visit(int p,U u,int z){
    if(p==0){
      if(++leaves==0)throw overflow_error("probe count");
      if(u<=width&&ok[z])check(D*(A+toZ(u)));
      return;
    }
    for(int d=alphabet;d<=9;d+=2)if(left[d]){
      U v=u+step[p][d];
      int w=z+carry[p][d];
      if(v>=period){v-=period;w-=corr;}
      if(w>=10000)w-=10000;
      if(w<0)w+=10000;
      left[d]--;visit(p-1,v,w);left[d]++;
    }
 }
 void suffix(int k,int factor,int r,Count rest,const Z& M,const Z& B){
    if(k==L){++leaves;check(Z(r));return;}
    // The leading part is odd, so D*q = suffix + 10^h mod 2*10^h.
    int h=k;
    while((2*ten[h])/factor<=B-A)h++;
    if(h>=L)throw logic_error("insufficient head length");
    left=rest;
    Z Q=2*ten[h]/factor, inverse;
    if(!mpz_invert(inverse.get_mpz_t(),M.get_mpz_t(),Q.get_mpz_t()))throw logic_error("inverse");
    period=toU(Q);
    if(period>>127)throw overflow_error("period");
    width=toU(B-A);
    corr=low(2*M);
    Z u0=remainder0(inverse*((r+ten[h])/factor)-A,Q);
    int z0=low((D*(A+u0)-r)/ten[h]);
    for(int p=1;p<=h-k;p++)for(int d=alphabet;d<=9;d+=2){
       Z delta=d*ten[k+p-1],du=remainder0(inverse*(delta/factor),Q);
       step[p][d]=toU(du);
       carry[p][d]=low((D*du-delta)/ten[h]);
    }
    if(L-h<4){ // Too few head digits for a four-digit filter.
      bool save[10000];copy(ok,ok+10000,save);fill(ok,ok+10000,true);
      visit(h-k,toU(u0),z0);
      copy(save,save+10000,ok);
    }else visit(h-k,toU(u0),z0);
 }
 void run(const string& sorted){
   bags++; original={};L=int(sorted.size());
   int S=0;D=1;
   for(char a:sorted){int d=a-'0';original[d]++;D*=d;S+=d;}
   D*=S;
   Z common=gcd(D,Z(9));if(S%common!=0)return;
   A=(Z(sorted,10)+D-1)/D;
   Z B=Z(string(sorted.rbegin(),sorted.rend()),10)/D;
   if(A>B)return;
   int k=0,factor=1;Z M=D;
   while(k<min(9,L)&&M%5==0){k++;factor*=5;M/=5;}
   for(int j=0;j<(1<<k);j++){
      int r=factor*j,temp=r;
      Count rest=original;
      bool good=true;
      for(int i=0;i<k;i++){if(--rest[temp%10]<0){good=false;break;}temp/=10;}
      if(!good)continue;
      if(k<L&&M%5==0)throw logic_error("nine-place contradiction failed");
      ++eligible;suffix(k,factor,r,rest,M,B);
   }
 }
};
void visitBags(string& a,int n,int minD){
   if(!n){Verifier().run(a);return;}
   for(int d=minD;d<=9;d+=2){a.push_back(char('0'+d));visitBags(a,n-1,d);a.pop_back();}
}
void run(int n,bool special=false){
   bags=eligible=leaves=exact=hits=0;
   string a;
   if(special)Verifier().run(string(21,'1')+"33");else visitBags(a,n,alphabet);
   cout<<n<<","<<bags<<","<<eligible<<","<<leaves<<","<<exact<<","<<hits<<endl;
}
int main(int argc,char** argv){
 bool control=argc==2&&string(argv[1])=="control";
 if(!control&&argc!=3)return 2;
 alphabet=control?1:3;
 ten[0]=1;for(int i=1;i<=50;i++)ten[i]=10*ten[i-1];
 for(int i=0;i<10000;i++){
   int x=i;ok[i]=true;
   for(int j=0;j<4;j++){int d=x%10;if(d<alphabet||d%2==0)ok[i]=false;x/=10;}
 }
 cout<<"digits,bags,eligible,suffixes,full_checks,hits"<<endl;
 if(control){for(int n=1;n<=9;n+=2)run(n);run(23,true);return hits==10?0:1;}
 int a=stoi(argv[1]),b=stoi(argv[2]);if(a<1||a%2==0||b<a||b>49)return 2;
 for(int n=a;n<=b;n+=2)run(n);
}
