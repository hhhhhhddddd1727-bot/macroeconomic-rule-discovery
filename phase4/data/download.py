"""Fetch public provider files, retaining provenance and rejecting changed bytes."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
from urllib.request import Request,urlopen
import os
BASE=Path(__file__).resolve().parent
SOURCES={
    'USMPD.xlsx':('https://www.frbsf.org/wp-content/uploads/USMPD.xlsx','5feac163a18b67d403b65007df31ee17d4e99c5d05d823f828908bb74b265bae'),
    'monetary-policy-surprises.zip':('https://www.frbsf.org/wp-content/uploads/monetary-policy-surprises.zip','0380660997fc82ac090cf7d694fc9613237ffef5f9156a5155c72330d492489e'),
}
def main():
    p=ArgumentParser()
    p.add_argument('--out',type=Path,default=BASE/'private')
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    for name,(url,expect) in SOURCES.items():
        r=Request(url,headers={'User-Agent':'MacroResearchPhase4/0.4 (source verification)'})
        with urlopen(r,timeout=45) as q:
            data=q.read()
        actual=sha256(data).hexdigest()
        print(name,len(data),actual)
        if actual!=expect:
            raise SystemExit(f'Provider bytes have changed for {name}; do not overwrite the retained vintage.')
        temp=a.out/(name+'.tmp'); temp.write_bytes(data); os.replace(temp,a.out/name)
if __name__=='__main__':main()
