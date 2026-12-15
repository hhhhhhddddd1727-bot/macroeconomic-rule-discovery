#!/usr/bin/env python3
"""Replay Lean and reject missing, duplicated or unapproved axiom records.

Run under the pinned environment: lake env python3 verify.py
No data, network or additional Python packages are used by this script.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'Verify.lean'
APPROVED = {'propext', 'Classical.choice', 'Quot.sound'}
TARGET = 'ba8fc4830d88b2b956edf9c77605ab93212e6db0'
REV = 'c98ae54af00eaefe79c51b2b278361ca94e59bfb'


def main():
    src = SOURCE.read_text(encoding='utf-8')
    names = re.findall(r'^theorem (\w+)', src, re.MULTILINE)
    requested = re.findall(r'^#print axioms Audit\.(\w+)$', src, re.MULTILINE)
    if not names or len(set(names)) != len(names) or names != requested:
        sys.exit('ERROR: print list does not match declarations')
    if re.search(r'\b(?:sorry|admit|axiom|native_decide|unsafe|implemented_by)\b', src):
        sys.exit('ERROR: unapproved source marker')
    if TARGET not in src or REV not in (HERE/'lakefile.toml').read_text(encoding='utf-8'):
        sys.exit('ERROR: target or dependency pin missing')
    version = subprocess.check_output(['lean', '--version'], text=True, cwd=HERE).strip()
    if 'version 4.25.2,' not in version:
        sys.exit('ERROR: expected Lean 4.25.2')
    cmd = ['lean', '-DwarningAsError=true', '-j2', 'Verify.lean']
    print('Research target:', TARGET)
    print('Declared mathlib revision:', REV)
    print('Verify.lean SHA-256:', sha256(SOURCE.read_bytes()).hexdigest())
    print(version)
    print('Command:', ' '.join(cmd), flush=True)
    p = subprocess.run(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       text=True, encoding='utf-8', check=False)
    print(p.stdout, end='')
    print('Compiler exit code:', p.returncode)
    if p.returncode:
        sys.exit(p.returncode)
    records = re.findall(
        r"'Audit\.(\w+)' (?:depends on axioms:\s*\[([^\]]*)\]|does not depend on any axioms)",
        p.stdout)
    if Counter(name for name, _ in records) != Counter(names):
        sys.exit('ERROR: incomplete or duplicate axiom output')
    uses = Counter()
    for name, raw in records:
        deps = {item.strip() for item in raw.split(',') if item.strip()}
        if deps - APPROVED:
            sys.exit(f'ERROR: {name} imports {sorted(deps-APPROVED)}')
        uses.update(deps)
    print('Checked theorem records:', len(records))
    for dep in sorted(uses):
        print('Transitive dependency:', dep, 'in', uses[dep], 'theorems')
    print('PASS: all theorem axiom lists are subsets of the declared Lean foundations.')


if __name__ == '__main__':
    main()
