from itertools import product
from math import prod,comb
import subprocess
for control in [0,1]:
 data=subprocess.check_output(['./exact','1','9']+['control']*control,text=True)
 for row in data.splitlines()[1:]:
  L,c,allow,nodes,leaves,total,hits=map(int,row.split()[:7]); assert c==comb(L+3+control,3+control)
  actual=[]
  for ds in product(range(3-control*2,10,2),repeat=L):
   n=0
   for d in ds:n=10*n+d
   if n%(prod(ds)*sum(ds))==0:actual.append(n)
  assert len(actual)==hits
  print(control,L,hits,actual)
