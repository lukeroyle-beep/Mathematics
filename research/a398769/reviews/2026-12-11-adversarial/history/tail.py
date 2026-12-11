from collections import Counter
from math import gcd
B=10**12
def verify(x):
 if not x:raise ValueError("arithmetic mismatch")
# 10 has order T=6*7^6 modulo 7^7. Write i=i0+jT.
# 10^T=1+c*7^7, so one linear step gives i modulo ord_{7^14}(10).
Q=7**7;M=Q*Q;T=6*(Q//7);U=Q*T
delta=pow(10,T,M)-1
verify(delta%Q==0 and gcd(delta//Q,Q)==1 and U<B and 2*U>B+2000000)
inv=pow(delta//Q,-1,Q)
inv6=pow(10**6,-1,M)
table={}
x=10**3;xi=pow(x,-1,M)
for i in range(3,T,6):
 table[x%Q]=(i,xi)
 x=x*10**6%M;xi=xi*inv6%M
verify(len(table)==T//6)
y=pow(10,B+1,M);e=pow(18,-1,M)
hist=Counter();cases=0
for L in range(B+1,B+2000001,2):
 beta=(7*y-25)*e%M;y=y*100%M
 i0,w=table[beta%Q]
 ww=(beta*w-1)%M
 verify(ww%Q==0)
 j=ww//Q*inv%Q
 i=i0+j*T
 while i<L:
  verify(i>=3 and i%6==3)
  mod=7**28
  rr=lambda t:(pow(10,t,9*mod)-1)//9
  n=(((7*rr(L-i-1)*10+5)*pow(10,i-1,mod)+7*rr(i-1))*10+5)%mod
  verify(n and n%M==0)
  t=14;n//=M
  while n%7==0:n//=7;t+=1
  hist[t]+=1;i+=U
 cases+=1
print("Odd lengths",cases,"pairs reaching depth 14",sum(hist.values()),"hist",sorted(hist.items()))
