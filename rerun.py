"""Run in the unzipped review directory under Python >= 3.10."""
from pathlib import Path
import sys,subprocess,hashlib
root=Path(__file__).resolve().parent
assert __debug__
print('Python',sys.version.split()[0],flush=True)
for directory,names in [('frozen','packets phys alarm one_sided routecheck late streams'),('tests','closed cold_disk erase broadcast clock algebra')]:
    for n in names.split():
        p=root/directory/(n+'.py')
        print('\n',p.relative_to(root),hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
        subprocess.run([sys.executable,'-EB',str(p)],cwd=p.parent,check=True)
print('ALL CHECKS PASSED')
