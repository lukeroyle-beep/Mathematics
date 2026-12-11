"""Replay the key tests in fresh temporary directories. No network or installs."""
import argparse, tempfile, subprocess, sys, filecmp, shutil, json
from pathlib import Path
root=Path(__file__).resolve().parent
def compare(file,expected):
    if not filecmp.cmp(file,expected,shallow=False):raise RuntimeError('Different result '+str(file))
def go(group,tmp,archive):
    folder=tmp/group
    shutil.copytree(root/group,folder)
    def cmd(*args,save=None):
        print(group,*args,flush=True)
        result=subprocess.run(list(map(str,args)),cwd=folder,check=True,stdout=subprocess.PIPE)
        if save:
            (folder/save).write_bytes(result.stdout)
        else:print(result.stdout.decode()[-260:],flush=True)
    def py(script,save=None):cmd(sys.executable,'-E',script,save=save)
    def build(source,out,*flags,gmp=True):
        cmd('g++','-O3','-std=c++17',*flags,source,'-o',out,*(['-lgmpxx','-lgmp'] if gmp else []))
    def same(name):compare(folder/name,root/group/name)
    if group=='full':
        for s,src in [('front','mixed_front.cpp'),('back','mixed_quotients.cpp')]:
            build(src,s)
            cmd('./'+s,'control',save=s+'_control.csv')
            same(s+'_control.csv')
            cmd('./'+s,1,47,save=s+'.csv')
            same(s+'.csv')
        py('check_mixed.py')
    if group=='history':
        for out,flags in [('nine101',[]),('comp101',['-DCOMPLEMENT'])]:
            build('nine101.cpp',out,*flags)
            cmd('./'+out,save=out+'-output.txt')
            same(out+'-output.txt')
        py('audit101.py')
        py('single.py','single.txt');same('single.txt')
        for s,o in [('family.py','family-output.txt'),('tail.py','tail-output.txt'),('odd_root.py','odd_roots.json')]:
            py(s,o);same(o)
        cert=json.loads((folder/'a1687.json').read_text())
        assert str(cert['s'])==json.loads((folder/'odd_roots.json').read_text())[0]['least_odd_s']
        a,L,i,D,S,delta,residue=(int(cert[k]) for k in ('a','L','s','d','S','s_minus_L','F_mod_9S'))
        assert a==1687 and 7*L-4==S==3**a and D==S//9 and i-L==delta>=0
        assert i%6==3 and i<2*D
        assert residue==(7*pow(10,L,9*S)-18*pow(10,i,9*S)-25)%(9*S)==0
        if archive:
            shutil.copyfile(archive,folder/'archive.zip')
            py('history.py','historical-output.txt');same('historical-output.txt')
        else:print('Historical archive rerun omitted. Use --archive with the pinned input for that check.')
    if group=='masks':
        build('distance.cpp','distance')
        cmd('./distance',save='distance.csv');same('distance.csv')
        py('project.py','low.csv');same('low.csv');same('neighbours.json')
        py('crosscheck.py','crosscheck.log');same('crosscheck.log')
    if group=='subsets':
        build('verify.cpp','verify',gmp=False);cmd('./verify',save='results.txt')
        def data(p):return [x.split()[:-1] for x in p.read_text().splitlines()[2:]]
        assert data(folder/'results.txt')==data(root/group/'results.txt')
        py('check.py')
    if group=='checks':
        for name,top,file in [('exact',35,'full.txt'),('audit45',39,'full39.txt')]:
            build(name+'.cpp',name)
            cmd('./'+name,1,top,save=file)
            def rows(x):return [t.split()[:-1] for t in x.read_text().splitlines()[1:]]
            assert rows(folder/file)==rows(root/group/file)
            control='control.txt' if name=='exact' else 'control45.txt'
            cmd('./'+name,1,9,'control',save=control)
            def control_rows(x):
                return [line.split() if line.startswith('witness') else line.split()[:-1]
                        for line in x.read_text().splitlines()[1:]]
            assert control_rows(folder/control)==control_rows(root/group/control)
        py('check.py')
    if group=='switches':
        py('extension.py','extension.txt');same('extension.txt')
        assert [r['suffix'] for r in json.loads((folder/'endings.json').read_text())]==[r['suffix'] for r in json.loads((root/'masks'/'controls.json').read_text())['controls']]
        py('verify_bound.py','bound.log');same('bound.log')
        py('construct.py','controls.csv');same('controls.csv')
    if group in ('twonine','twoseven','structure'):
        expected={'analyzetest':'determinants','verify':'checks'}
        for f in sorted(folder.glob('*.py')):
            out=expected.get(f.stem,f.stem)+'.txt'
            py(f.name,out)
            same(out)
    print(group,'PASS',flush=True)
def main():
    if not __debug__:raise ValueError('Use ordinary Python')
    groups=['full','history','checks','subsets','masks','switches','structure','twoseven','twonine']
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path)
    parser.add_argument('--only',nargs='+',choices=groups)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        for group in args.only or groups:go(group,Path(d),args.archive)
if __name__=='__main__':main()
