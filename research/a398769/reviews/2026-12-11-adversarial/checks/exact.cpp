// Independent A398769 audit, literal decimal digits. No suffix tables,
// no assumptions from a published proof, no normalization of digits.
// g++ -std=c++17 -O3 exact.cpp -o exact && ./exact 1 35
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <chrono>
using namespace std;
using U=__uint128_t;
using C=array<int,5>;
U tens[36],rep[36], step,initial, sub[36][5], divi;
int len, cut; C count0,rem;
uint64_t nodes,leaves,allowed,allsets,total;
unsigned hits;
bool control;
string dec(U x) { string a; do{a+=char(48+x%10);x/=10;}while(x); reverse(a.begin(),a.end());return a;}
void fail(string x) {cerr<<"ERROR "<<x<<"\n";exit(1);}
void hit(U n) {
    C ck{}; U p=1; int s=0;
    for (char c:dec(n)){
        int d=c-'0';
        if(!(d&1))fail("bad hit");
        ck[d/2]++; p*=d; s+=d;
    }
    if (ck!=count0 || p*s!=divi || n%(p*s)) fail("literal check");
    hits++;if(!control)cout<<"witness "<<dec(n)<<"\n";
}
// Need tail congruent to r mod step among exactly k remaining digits.
void search(int k,U r,U prefix) {
    ++nodes;
    if(k==cut){
        ++leaves;
        U lo=rep[k],hi=tens[k]-1;
        if(r<lo)r+=step;
        if(r>hi)return;
        ++total;
        C left=rem; U a=r;
        for(int t=k;t>0;--t) {
            int d=a%10;
            if(!(d&1)|| --left[d/2]<0)return;
            a/=10;
        }
        hit(prefix*tens[k]+r); return;
    }
    for(int j=0;j<=4;++j) if(rem[j]){
        rem[j]--; U a=sub[k-1][j];
        search(k-1,(r<a?r+step:r)-a,prefix*10+(2*j+1));
        rem[j]++;
    }
}
void scan(){
    ++allsets;
    int sum=0; U p=1;
    for(int j=0;j<=4;++j){
        sum+=(2*j+1)*count0[j];
        for(int d=0;d<count0[j];++d)p*=2*j+1;
    }
    divi=p*sum;
    // n is odd, n=sum mod 9. Sieve by all 18 classes of q.
    int j0=-1;
    for(int j=0;j<18;++j){
        int a=(divi%18)*j%18;
        if((a&1)&&a%9==sum%9){j0=j;break;}
    }
    if(j0==-1)return;
    int g=gcd(18,int(divi%18));
    step=divi*(18/g); initial=divi*j0;
    if(initial>=step||step==0)fail("range");
    if(initial>=tens[len])return;
    ++allowed;
    cut=0;
    while(cut<len&&8*rep[cut+1]<step)++cut;
    rem=count0;
    for(int k=cut;k<len;++k)for(int j=0;j<=4;++j)sub[k][j]=(tens[k]*(2*j+1))%step;
    search(len,initial,0);
}
void make_counts(int j,int n){
    if(j==4){count0[4]=n;scan();return;}
    for(int k=0;k<=n;++k){count0[j]=k;make_counts(j+1,n-k);}
}
int main(int argc,char**argv){
    if(argc<3||argc>4)return 1;
    int a=stoi(argv[1]),b=stoi(argv[2]); control=argc==4;
    // 18*9^35*315 < 2e37 and all intermediate values < 2^128.
    if(a<1||a>b||b>35||(control&&b>11))return 1;
    tens[0]=1;
    for(int k=1;k<=35;k++){tens[k]=tens[k-1]*10;rep[k]=rep[k-1]*10+1;}
    cout<<"length multisets searched nodes leaves numbers hits seconds\n";
    for(len=a;len<=b;len++){
        auto start=chrono::steady_clock::now();
        allsets=allowed=nodes=leaves=total=hits=0;
        count0={};make_counts(control?0:1,len);
        cout<<len<<" "<<allsets<<" "<<allowed<<" "<<nodes<<" "<<leaves<<" "<<total<<" "<<hits<<" "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
