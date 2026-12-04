"""Fixed algebra controls; no numerical batch or coverage extension."""
import hashlib, json, math
from pathlib import Path

def require(ok, message):
    if not ok:
        raise ValueError(message)

def v3(n):
    require(n > 0, 'positive valuation argument required')
    v = 0
    while n % 3 == 0:
        n //= 3
        v += 1
    return v

def decimal_residue(L, s, modulus):
    z = pow(10, L, 9 * modulus)
    require(z % 9 == 1, 'repunit division is not exact')
    return (7 * ((z - 1) // 9) - 2 - 2 * pow(10, s, modulus)) % modulus

primes = []
candidate = 5
while len(primes) < 44:
    if candidate != 7 and all(candidate % d for d in range(2, math.isqrt(candidate) + 1)):
        primes.append(candidate)
    candidate += 1
terms = [(1280 + ell - 1) // ell for ell in primes]
require(sum(terms) == 1276, 'union-bound sum differs')

# Check every residue h modulo7 directly at the smallest L=1 mod6.
mod49 = []
for h in range(7):
    s = 3 + 6*h
    residue = (7*pow(10, 1, 49) - 18*pow(10, s, 49) - 25) % 49
    require(residue == -21*(1+h) % 49, 'mod49 identity differs')
    require((residue == 0) == (h == 6), 'depth-two class differs')
    mod49.append(dict(h=h, residue=residue))

# Retained prefix from the reviewed morning control, checked directly below.
a = 37
L = (3**a + 4)//7
p = a-16
r = 19661902413
H = (L-1-r)//(2*3**p)
roots = [q for q in range(2401) if decimal_residue(L, r+2*3**p*q, 7**5) == 0]
require(roots == [183], 'partial completion root differs')
q = roots[0]
controls = []
for k, expected_u in ((88,1456),(353,1115)):
    u0 = (q-6561*k) % 2401
    require(u0 == expected_u, 'coarse increment interpretation differs')
    pair = []
    for u in (u0,u0+2401):
        U = u+6561*k
        s = r+2*3**p*U
        require(0 <= u < 6561 and 0 <= U <= H and 3 <= s < L, 'position out of range')
        require(decimal_residue(L,s,25*3**(a-14)*7**5) == 0, 'original partial-divisor failure')
        full_sum_residue = decimal_residue(L,s,3**a)
        require(full_sum_residue != 0, 'control unexpectedly full-sum compatible')
        pair.append(dict(u0=u,U=U,s=s,gcd=math.gcd(L,s),full_sum_residue=full_sum_residue))
    require([row['gcd'] for row in pair] == [181,1], 'gcd rescue differs')
    controls.append(dict(k=k,positions=pair))

def coefficients(word):
    digits = [int(c) for c in reversed(word)]
    L = len(digits)
    A = [i for i,d in enumerate(digits) if d == 3]
    require(all(d in (1,3) for d in digits), 'invalid reduced word')
    return [math.comb(L,j+1)+2*sum(math.comb(i,j) for i in A if i>=j) for j in range(L)]

def carry_test(B,K):
    C = B[0]
    for j in range(K//2):
        if C%9:
            return False
        C = C//9 + (B[j+1] if j+1<len(B) else 0)
    return K%2 == 0 or C%3 == 0

carry_controls=[]
for word in ('1','3','111','333','11313','131113311','333333333'):
    m=int(word);B=coefficients(word);b=word.count('3');L=len(word);w=L+2*b;K=L+b+v3(w)
    require(sum(9**j*c for j,c in enumerate(B))==m and B[0]==w,'coefficient identity failed')
    thresholds=sorted(set((0,1,2,v3(m),v3(m)+1,K)))
    for threshold in thresholds:
        require(carry_test(B,threshold)==(m%3**threshold==0),'carry cutoff failed')
    n=int(''.join(str(3*int(d)) for d in word))
    P=math.prod(int(d) for d in str(n));S=sum(int(d) for d in str(n))
    require(n==3*m and (n%(P*S)==0)==(m%(3**(L+b)*w)==0),'original reduction failed')
    carry_controls.append(dict(word=word,coefficients=B,K=K,v3_m=v3(m),thresholds=thresholds))

predicate_controls=[]
for n,full_expected in ((135,True),(357937935933375,False)):
    digits=list(map(int,str(n)));P=math.prod(digits);S=sum(digits)
    require(n%(P*S)==0 if full_expected else n%(P*S)!=0,'original predicate control failed')
    require(n%P==0 and n%S==0,'separate-divisor control failed')
    predicate_controls.append(dict(n=n,P=P,S=S,full_divisor_pass=full_expected,contains_one=1 in digits))

print(json.dumps(dict(scope='Fixed algebra and original-digit controls only; no search or coverage extension.',
    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    union_bound=dict(primes=primes,terms=terms,total=sum(terms),remaining_at_least=1280-sum(terms)),
    mod49=mod49,partial_controls=controls,carry_controls=carry_controls,predicate_controls=predicate_controls),indent=2))
