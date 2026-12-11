// C++17. Prove a minimum distance on the projected low strings, using
// differences of two unknown solutions. Requires GMP and gmpxx.
#include <gmpxx.h>
#include <array>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using Z=mpz_class;
Z powi(unsigned x,int k){ Z z; mpz_ui_pow_ui(z.get_mpz_t(),x,k); return z; }
Z residue(const Z&x,const Z&m){ Z z;mpz_mod(z.get_mpz_t(),x.get_mpz_t(),m.get_mpz_t());return z; }
Z inverse(const Z&x,const Z&m){ Z z; if(!mpz_invert(z.get_mpz_t(),x.get_mpz_t(),m.get_mpz_t()))throw logic_error("inverse");return z; }
bool signed_decimal(Z n,int width){
 if(n<0)n=-n;
 for(int j=0;j<width && n!=0;j++){
  auto a=mpz_tdiv_q_ui(n.get_mpz_t(),n.get_mpz_t(),10);
  if(a==9)++n;
  else if(a>1)return false;
 }
 return n==0;
}
struct Search{
 int d,t;
 Z M,R;
 vector<Z> u;
 array<unsigned long long,5> seen{},pass{};
 void visit(int j,int weight,const Z&v){
  if(weight){
   ++seen[weight];
   if((v<=R&&signed_decimal(v,d))||(v>=M-R&&signed_decimal(v-M,d)))++pass[weight];
  }
  if(weight==4)return;
  for(;j<t;j++){
   Z a=v+u[j]; if(a>=M)a-=M;
   visit(j+1,weight+1,a);
   if(weight){Z b=v-u[j];if(b<0)b+=M;visit(j+1,weight+1,b);}
  }
 }
 void run(int L,int digits){
  d=digits; t=L-4-d; int b=(373-L)/2;
  M=7*powi(3,L+b-1);R=(powi(10,d)-1)/9;
  if(R>=M)throw logic_error("uniqueness");
  Z w=inverse(powi(10,t),M);
  for(int j=0;j<t;j++){u.push_back(w);w=residue(10*w,M);}
  visit(0,0,0);
  long long count=1;
  for(int k=1;k<=4;k++){
   count=count*(t+1-k)/k;
   cout<<L<<","<<d<<","<<t<<","<<k<<","<<seen[k]<<","<<pass[k]<<endl;
   if(seen[k]!=(count<<(k-1)) || pass[k])throw logic_error("claim does not hold");
  }
 }
};
int main(){
 for(int i=-1111;i<=1111;i++){
  bool ok=false;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++)
    for(int e=-1;e<=1;e++)if(1000*a+100*b+10*c+e==i)ok=true;
  if(ok!=signed_decimal(i,4))throw logic_error("decoder");
 }
 cout<<"length,prefix,tail,changes,patterns,possible"<<endl;
 Search().run(245,148); Search().run(247,149);
}
