"""Run archived specifications in an isolated build directory."""
import argparse, filecmp, shutil, subprocess, sys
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
        if target.exists():
            assert target.samefile(original) or (target.is_dir() and all((target/f.name).is_file() and filecmp.cmp(target/f.name,f,shallow=False) for f in original.iterdir() if f.is_file())),f'Unexpected input at {target}'
        else:
            try:target.symlink_to(original,target_is_directory=True)
            except OSError:shutil.copytree(original,target)
for f in (BASE/'src'/'experiments').glob('*.py'):
    shutil.copy2(f,out/f.name)
shutil.copy2(BASE/'experiments'/'protocol.md',out/'protocol.md')
for role in roles:
    for script in sets[role][1]:
        subprocess.run([sys.executable,str(out/script)],check=True,cwd=out)
