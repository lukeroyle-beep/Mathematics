from math import gcd
from collections import Counter
def verify(x):
 if not x:raise ValueError("inconsistent arithmetic")
A=1699
Lstar=(3**A+4)//7
M=3**A
T=((7*pow(10,Lstar,9*M)-25)//9*pow(2,-1,M))%M
# Target differs from the target at exponent a by a multiple of 3^a.
r=0;d=1;x=1;y=10
hist=Counter();actual=0;miss=0;complete=[];rows=[]
for k in range(3,A+1):
 for b in range(3):
  if (x-T)%(27*d)==0:break
  x=x*y%M; r+=d
 else:raise ValueError("missing lift")
 d*=3;y=pow(y,3,M)
 if k<31 or (k-31)%6:continue
 s=r if r%2 else r+d; L=(3**k+4)//7
 verify(3<=s<2*d and s%6==3 and 2*d>L)
 verify((7*pow(10,L,81*d)-18*pow(10,s,81*d)-25)%(81*d)==0)
 if s>=L: miss+=1;rows.append([k,'outside',0,0]); continue
 actual+=1
 # Independently check both the literal sum and the shallow 7-power test.
 def nmod(u):
  def rep(t): return (pow(10,t,9*u)-1)//9
  return (((7*rep(L-s-1)*10+5)*pow(10,s-1,u)+7*rep(s-1))*10+5)%u
 verify(nmod(25*3**k)==0)
 v=1
 while v<=15 and nmod(7**v)==0:v+=1
 verify(2<=v<=15 and v<=L-2)
 rows.append([k,'in',v-1,nmod(7**v)])
 hist[v-1]+=1
 if k in (1579,1603,1687,1693,1699):print(k,'v7',v-1,'mod',7**v,'residue',nmod(7**v),'gcd',gcd(L,s))
 if gcd(L,s)==1:complete.append(k)
print('power family',len(rows),'miss',miss,'inside',actual,'coprime',len(complete),'v7',hist)
print('tail',rows[-16:])
print('first a with comparison true',next(i for i in range(31,1802) if 3**i>7*624000**61*(i+20)**122))
print('middle nine',pow(10,22844784090,3**24),(10*pow(10,22844784090,3**24)**2+18*pow(10,22844784090,3**24)-1)%3**24)
print('terminal nine',pow(10,2360554,3**16),(pow(10,2360554,3**16)+17)%3**16)
