// Independent A398769 audit on literal decimal digit intervals.
// Compile with g++ -std=c++17 -O3 audit45.cpp -o audit45 -lgmpxx -lgmp
// ./audit45 1 45 ; ./audit45 1 9 control
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <chrono>
#include <gmpxx.h>
using namespace std;
using Z=mpz_class;
using U=__uint128_t;
using C=array<int,5>;
Z tens[47],rep[47], step,initial, divi;
int len,cut,top,mind;
C count0,rem;
uint64_t nodes,leaves,allowed,allsets,total,hits;
bool control;
char digits[46];
void fail(string x) {cerr<<"ERROR "<<x<<"\n";exit(1);}
void hit() {
    C ck{}; Z p=1,n=0; int s=0;
    for (int i=len-1;i>=0;i--){
        int d=digits[i];
        if(!(d&1)||d<mind||d>9)fail("bad digit");
        ck[d/2]++; p*=d; s+=d; n*=10; n+=d;
    }
    if (ck!=count0 || p*s!=divi || n%(p*s)!=0) fail("literal check");
    hits++; cout<<"witness "<<n<<"\n";
}
U compact(const Z& x){
    if(x<0||x>=(Z(1)<<127))fail("range");
    U v=0; size_t cnt=0; mpz_export(&v,&cnt,-1,sizeof(v),0,0,x.get_mpz_t());
    return v;
}
template<typename T> T number(const Z& x){return x;}
template<> U number<U>(const Z& x){return compact(x);}
template<typename T> int last(const T& x){return mpz_fdiv_ui(x.get_mpz_t(),10);}
template<> int last<U>(const U& x){return x%10;}
template<typename T> struct Tree {
    T lo,hi,w,sub[46][5];
    void prepare(){
        lo=number<T>(rep[cut]*mind);hi=number<T>(tens[cut]-1);
        w=number<T>(step);
        for(int k=cut;k<top;++k)for(int j=0;j<=4;++j)sub[k][j]=number<T>((tens[k]*(2*j+1))%step);
        search(top,number<T>(initial));
    }
    // Tail of k remaining digits has to be r modulo w.
    void search(int k,T r) {
        ++nodes;
        if(k==cut){
            ++leaves;
            if(r<lo)r+=w;
            if(r<lo||r>hi)return;
            ++total;
            C left=rem;
            for(int j=0;j<k;++j) {
                int d=last(r);
                if(!(d&1)|| --left[d/2]<0)return;
                digits[j+len-top]=d; r/=10;
            }
            hit(); return;
        }
        for(int j=0;j<=4;++j) if(rem[j]){
            rem[j]--; const T& a=sub[k-1][j];digits[k-1+len-top]=2*j+1;
            T r2=r; if(r2<a)r2+=w;r2-=a;
            search(k-1,r2); rem[j]++;
        }
    }
};
Tree<U> small; Tree<Z> big;
void scan(){
    ++allsets;
    int sum=0; Z p=1;
    for(int j=0;j<=4;++j){
        sum+=(2*j+1)*count0[j];
        for(int d=0;d<count0[j];++d)p*=2*j+1;
    }
    divi=p*sum;
    // n is odd, n=sum mod 9. Sieve all 18 classes of q.
    int j0=-1,md=mpz_fdiv_ui(divi.get_mpz_t(),18);
    for(int j=0;j<18;++j){
        int a=md*j%18;
        if((a&1)&&a%9==sum%9){j0=j;break;}
    }
    if(j0==-1)return;
    step=divi*(18/gcd(18,md)); initial=divi*j0;
    if(initial>=step||step==0)fail("range");
    if(initial>=tens[len])return;
    rem=count0; top=len;
    // Solve 10X+d = initial (mod step). When 5|step, there is
    // at most one possible odd d, from the congruence modulo 5.
    while(top&&step%5==0){
        int d=mpz_fdiv_ui(initial.get_mpz_t(),5);
        if(!(d&1))d+=5;
        if(--rem[d/2]<0)return;
        digits[len-top]=d;
        int g=gcd(10,int(mpz_fdiv_ui(step.get_mpz_t(),10)));
        bool found=false;
        for(int j=0;j<10/g;j++) {
            Z v=initial+step*j-d;
            if(v%10==0){
                initial=v/10; step/=g; found=true;break;
            }
        }
        if(!found)return;
        --top;
        if(top&&step%2!=0){
            if(initial%2==0)initial+=step;
            step*=2;
        }
        if(initial<0||initial>=step)fail("digit lift");
    }
    if(initial>=tens[top])return;
    ++allowed;
    cut=0;
    while(cut<top&&(9-mind)*rep[cut+1]<step)++cut;
    if(step<(Z(1)<<127)&&cut<=38)small.prepare();
    else big.prepare();
}
void make_counts(int j,int n){
    if(j==4){count0[4]=n;scan();return;}
    for(int k=0;k<=n;++k){count0[j]=k;make_counts(j+1,n-k);}
}
int main(int argc,char**argv){
    if(argc<3||argc>4)return 1;
    int a=stoi(argv[1]),b=stoi(argv[2]); control=argc==4; mind=control?1:3;
    if(a<1||a>b||b>45||(control&&b>11))return 1;
    tens[0]=1;
    for(int k=1;k<=45;k++){tens[k]=tens[k-1]*10;rep[k]=rep[k-1]*10+1;}
    cout<<"length multisets searched nodes leaves numbers hits seconds\n";
    for(len=a;len<=b;len++){
        auto start=chrono::steady_clock::now();
        allsets=allowed=nodes=leaves=total=hits=0;
        count0={};make_counts(control?0:1,len);
        cout<<len<<" "<<allsets<<" "<<allowed<<" "<<nodes<<" "<<leaves<<" "<<total<<" "<<hits<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
