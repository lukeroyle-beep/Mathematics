from zipfile import ZipFile
from hashlib import sha256
from pathlib import Path
from collections import Counter
import subprocess
def verify(b):
 if not b: raise ValueError("Control failure")
archive=Path('archive.zip')
verify(sha256(archive.read_bytes()).hexdigest()=='b657f158d6362c77c570b87c3c193fe54c6f3c385889379edf5bf79b71f05c0a')
z=ZipFile(archive)
read=lambda path:z.read('A398769-research/'+path)
verify(z.testzip() is None)
digests=read('SHA256SUMS.txt').decode().splitlines()
for line in digests:
 h,f=line.split(maxsplit=1);verify(sha256(read(f)).hexdigest()==h)
verify(len(set(digests))==27)
csv=read('valuation/candidates.csv')
verify(sha256(csv).hexdigest()=='919c091c978ee1e6011f9239fadbba675985714f286d8dcffa1a29ed043cf8e4')
pairs=[tuple(map(int,row.split(b','))) for row in csv.splitlines()]
verify(len(set(pairs))==len(pairs)==74601)
print('Archive hash, 27 members, candidate file, uniqueness verified.',flush=True)
# Formula for the word via an independent modular repunit calculation
def nmod(L,i,M):
 rep=lambda t:(pow(10,t,9*M)-1)//9
 a,b=L-i-1,i-1
 return ((((7*rep(a)*10+5)*pow(10,b,M))+7*rep(b))*10+5)%M
hist=Counter()
for L,i in pairs:
 verify(5<=L<=10**12 and L%2 and 3<=i<L and i%6==3)
 n=nmod(L,i,7**28)
 verify(n and n%7**22==0)
 t=0
 while n%7==0: n//=7;t+=1
 hist[t]+=1
 verify(nmod(L,i,7*L-4)!=0)
for L in range(5,30,2):
 for i in range(3,L):
  n=int('7'*(L-i-1)+'5'+'7'*(i-1)+'5')
  verify(n%7**(L-2)!=0)
  verify(n%7**28==nmod(L,i,7**28))
print('All 74,601 failed the digit sum. Valuations',sorted(hist.items()),flush=True)
cpp=read('valuation/floor-sum/scan.cpp')
print('Rebuilding floor-sum scanner',sha256(cpp).hexdigest(),flush=True)
Path('checked-scan.cpp').write_bytes(cpp)
subprocess.run(['g++','-O3','-std=c++17','-DDEPTH=11','checked-scan.cpp','-o','checked-scan'],check=True)
r=subprocess.run(['./checked-scan','1000000000000'],check=True,stdout=subprocess.PIPE,text=True)
out=r.stdout.splitlines()
print('Summary',out[-1],flush=True)
verify(sorted(tuple(map(int,row.split()[1:])) for row in out[:-1])==sorted(pairs))
print('Exact set match, 74,601 pairs.',flush=True)
