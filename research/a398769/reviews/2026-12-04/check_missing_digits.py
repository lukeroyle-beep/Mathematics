"""Three retained-case algebra controls, not a new search or coverage claim."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path('/Users/lukesmacminim41/Research/runs/a398769')
c=json.loads((ROOT/'config.json').read_text());sys.path.insert(0,c['source'])
from verifiers import recover_from_blocks,decimal_word
from local_information import phase_values
from common import require
rows=[]
for a in (37,43,49):
    p=a-16;P0=3**p;L=(3**a+4)//7
    sa=recover_from_blocks(a,lambda:None);r=sa%(2*P0);U=(sa-r)//(2*P0)
    H=(L-1-r)//(2*P0);_,d,e=phase_values(a)
    q=(e-(r-3)//6)*pow(3**(p-1),-1,2401)%2401
    # Enumerate only the 2401 classes of the algebraic normal form.
    roots=[t for t in range(2401) if decimal_word(L,r+2*P0*t,7**5)==0]
    require(roots==[q],'root formula differs from original decimal blocks')
    values=list(range(q,H+1,2401))
    Q=25*3**(p+2)*7**5
    for t in values:
        position=r+2*P0*t
        require(3<=position<L and decimal_word(L,position,Q)==0,'partial-divisor control failed')
    require(H in (3074764,3074765) and len(values) in (1280,1281),'constant bound mismatch')
    require((sa<L)==(U<=H),'actual range normal form failed')
    residue=(7*pow(10,L,7**5)-18*pow(10,sa,7**5)-25)%(7**5)
    require((residue==0)==(U%2401==q),'representative depth-five equivalence failed')
    require((7*pow(10,L,9*3**a)-18*pow(10,sa,9*3**a)-25)%(9*3**a)==0,'formal full-sum congruence failed')
    if sa<L:require(decimal_word(L,sa,25*3**a)==0,'original actual full-sum control failed')
    rows.append({'a':a,'p':p,'r':r,'actual_U':U,'H':H,'q':q,'partial_completion_count':len(values),'actual_inside_word':sa<L,'representative_depth_five_pass':U%2401==q,'original_actual_word_checked':sa<L,'partial_divisor_checks':len(values),'k468_prefix_u_cap':H-468*6561})
print(json.dumps({'scope':'Three already covered exponents; exact algebra controls, no search extension, no full witness or universal proof.','source_revision':c['revision'],'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'rows':rows},indent=2))
