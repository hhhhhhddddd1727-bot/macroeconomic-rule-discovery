"""Run archived specifications in an isolated build directory."""
import argparse, shutil, subprocess, sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser()
a.add_argument('--scope',choices=['national','state','all'],default='all')
a.add_argument('--output',type=Path,default=BASE/'build'/'reproduction')
c=a.parse_args()
out=c.output.resolve();out.mkdir(parents=True,exist_ok=True)
sets={'national':(['input','vintage_input'],['test_rules.py','test_vintages.py']),
      'state':(['state_input'],['state_test.py','division_test.py'])}
roles=list(sets) if c.scope=='all' else [c.scope]
for role in roles:
    for directory in sets[role][0]:
        original=BASE/'data'/'raw'/directory
        assert original.is_dir(),f'Missing {directory}. Run src/collect_data.py first.'
        target=out/directory
        if target.exists():assert target.samefile(original),f'Unexpected input at {target}'
        else:target.symlink_to(original,target_is_directory=True)
for f in (BASE/'src'/'experiments').glob('*.py'):
    shutil.copy2(f,out/f.name)
shutil.copy2(BASE/'experiments'/'protocol.md',out/'protocol.md')
for role in roles:
    for script in sets[role][1]:
        subprocess.run([sys.executable,str(out/script)],check=True,cwd=out)
