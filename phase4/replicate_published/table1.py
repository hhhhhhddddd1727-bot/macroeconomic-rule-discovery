"""Replicate Acosta et al. (2026), FRBSF WP 2025-30 Table 1.

See README.md. No raw data or factor rows are written to the publishable tree.
R code in the archive is a methods reference; no downloaded code is executed.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from json import dumps
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parent / 'data' / 'private'
BASE = 'https://www.frbsf.org/wp-content/uploads/'
DIGEST = {'USMPD.xlsx':'5feac163a18b67d403b65007df31ee17d4e99c5d05d823f828908bb74b265bae',
          'monetary-policy-surprises.zip':'0380660997fc82ac090cf7d694fc9613237ffef5f9156a5155c72330d492489e'}
SHEETS = {'STMT':'Statements', 'PC':'Press Conferences',
          'ME':'Monetary Events','MIN':'Minutes'}
# Transcribed numeric cells and displayed date columns from page 14 (PDF page 16).
# Blank printed cells are not tested or filled in.
TARGETS = [
    ('Full sample', '1994','2024',   [3.73, None,4.09,1.43,None]),
    ('Since PC','2011-04','2024',    [2.41,2.73,3.05,1.10,-0.14]),
    ('Pre-liftoff','2011-04','2022-01',[2.02,1.60,2.50,.92,.23]),
    ('Post-liftoff','2022-03','2024',[3.52,4.07,4.67,1.62,-.27]),
    ('Pre-ZLB','1994','2008',        [4.76,None,5.03,2.35,None]),
    ('Between ZLB','2015','2019',    [1.88,1.77,2.72,1.12,.44]),
]


def inputs(folder, fetch):
    files = {}
    for name, wanted in DIGEST.items():
        path = folder/name
        if not path.exists() and fetch:
            req = Request(BASE+name, headers={'User-Agent':'USMPD table replication'})
            with urlopen(req, timeout=45) as r:
                payload = r.read()
            if sha256(payload).hexdigest() != wanted:
                raise ValueError(f'{name}: live file differs from dated snapshot; no overwrite.')
            folder.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as out:
                out.write(payload)
        if not path.is_file():
            raise FileNotFoundError(f'{name}: supply pinned file or use --fetch.')
        files[name] = path.read_bytes()
        if sha256(files[name]).hexdigest() != wanted:
            raise ValueError(f'{name}: snapshot mismatch')
    with ZipFile(BytesIO(files['monetary-policy-surprises.zip'])) as z:
        def read(k):
            return pd.read_csv(z.open(k),index_col='Date',parse_dates=['Date'])
        yc = read('y1.csv').SVENY01
        if not yc.index.is_monotonic_increasing or not yc.index.is_unique:
            raise ValueError('Unsorted or repeated daily yield key')
        official = pd.concat([read('mps.csv'),read('mps_minutes.csv')],axis=1).sort_index()
        inner = {k:sha256(z.read(k)).hexdigest() for k in z.namelist()}
    xls = pd.read_excel(BytesIO(files['USMPD.xlsx']),sheet_name=list(SHEETS.values()))
    dat = {}
    for k, name in SHEETS.items():
        f = xls[name]
        f.index = pd.to_datetime(f.date_time).dt.normalize()
        if f.index.has_duplicates or not f.index.is_monotonic_increasing:
            raise ValueError(f'{k}: event date ambiguity')
        cols = ['MP1','MP2','ED2','ED3','ED4']
        if k == 'MIN':
            cols = cols[1:]
            f = f.loc['2005':]
        dat[k] = f[cols].dropna()
    return dat, yc.diff(), official, inner


def factors(dat,dy,cut):
    """Separate centered and standardized PCA, one-year rescaling, all eligible events."""
    mps,diag = {},[]
    for k, df in dat.items():
        x = df.loc[:cut]
        z = (x-x.mean())/x.std(ddof=1)
        _,_,vt = np.linalg.svd(z.to_numpy(),full_matrices=False)
        pc = z @ vt[0]
        obs = pd.concat([pc.rename('pc'),dy.rename('yield_change')],axis=1,join='inner').dropna()
        slope = obs.pc.cov(obs.yield_change)/obs.pc.var(ddof=1)
        mps[k] = slope*pc
        diag.append(dict(cutoff=str(cut),series=k,n_factor=len(pc),n_normalizer=len(obs),
            missing_yield_dates=';'.join(pc.index.difference(obs.index).strftime('%Y-%m-%d')),
            explained_share=np.linalg.norm(pc)**2/(z.shape[1]*(len(z)-1))))
    return pd.DataFrame(mps).sort_index(),diag


def check_table(paper,first_pc=False):
    records = []
    first_date = paper.PC.first_valid_index().strftime('%Y-%m-%d')
    for label,a,b,printed in TARGETS:
        if first_pc and a=='2011-04':
            a = first_date
        v = paper.loc[a:b]
        metrics = list(SHEETS)+['corr_STMT_PC']
        values = list(v.std(ddof=1)*100)+[v.STMT.corr(v.PC)]
        counts = list(v.count())+[len(v[['STMT','PC']].dropna())]
        for metric,estimate,n,target in zip(metrics,values,counts,printed):
            if target is None:
                continue
            records.append(dict(sample=label,start=a,end=b,statistic=metric,
                units='correlation' if metric.startswith('corr') else 'basis_points',
                n=int(n),published=target,replicated=estimate,
                difference=estimate-target,agrees_to_printed_precision=bool(round(estimate,2)==target)))
    return pd.DataFrame(records)


def correlations_not_slopes(paper):
    rows = []
    for sample, a, b, published in TARGETS:
        if published[-1] is None:
            continue
        d = paper.loc[a:b,['STMT','PC']].dropna()
        rows.append(dict(sample=sample,n=len(d),published=published[-1],
            pearson=d.STMT.corr(d.PC),
            slope_PC_on_STMT=d.STMT.cov(d.PC)/d.STMT.var(),
            slope_STMT_on_PC=d.STMT.cov(d.PC)/d.PC.var()))
    return pd.DataFrame(rows)


def main():
    ap = ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path, default=DEFAULT)
    ap.add_argument('--fetch',action='store_true', help='Download missing matching snapshots only.')
    ap.add_argument('--output',type=Path,default=HERE)
    cfg = ap.parse_args()
    dat,dy,official,inner = inputs(cfg.input, cfg.fetch)
    paper, diag1 = factors(dat,dy,'2024-12-31')
    live, diag2 = factors(dat,dy,'2026-12-31')
    if not live.index.equals(official.index) or not live.isna().equals(official.isna()):
        raise ValueError('Live supplied factor and reconstruction keys or coverage differ.')
    delta = (live-official).abs()
    max_error = delta.max().max()
    if max_error>1e-10:
        raise ValueError(f'Live factor discrepancy {max_error} exceeds 1e-10 pp')
    result = check_table(paper)
    sens = check_table(paper,first_pc=True)
    matched = int(result.agrees_to_printed_precision.sum())
    audit = {'url_prefix':BASE,'files':DIGEST,'zip_members':inner,
        'last_yield_date':str(dy.index.max().date()),
        'supplied_factor_counts':{k:int(v) for k,v in live.count().items()},
        'live_max_abs_difference_pp':{k:float(v) for k,v in delta.max().items()},
        'table_numeric_cells':len(result),
        'first_pc_sensitivity_first_date': str(paper.PC.first_valid_index().date()),
        'first_pc_sensitivity_matching_two_decimals': int(sens.agrees_to_printed_precision.sum()),
        'table_cells_matching_two_decimals':matched,
        'table_mismatches':result[~result.agrees_to_printed_precision].to_dict(orient='records'),
        'pre_liftoff_MIN_through_Feb_2022_alternate_sd_bp':
            float(paper.MIN.loc['2011-04':'2022-02'].std(ddof=1)*100)}
    cfg.output.mkdir(exist_ok=True,parents=True)
    result.to_csv(cfg.output/'table1_comparison.csv',index=False,float_format='%.12g')
    sens.to_csv(cfg.output/'first_pc_sensitivity.csv',index=False,float_format='%.12g')
    correlations_not_slopes(paper).to_csv(cfg.output/'correlations_not_slopes.csv',
                                          index=False,float_format='%.12g')
    pd.DataFrame(diag1+diag2).to_csv(cfg.output/'normalization.csv',index=False,float_format='%.12g')
    (cfg.output/'replication.json').write_text(dumps(audit,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(f"Reproduced {matched}/{len(result)} cells, {int(live.count().sum())} live factors matched")
    print(result[~result.agrees_to_printed_precision].to_string(index=False))
    print(f"First-PC date sensitivity: {sens.agrees_to_printed_precision.sum()}/{len(sens)}")


if __name__=='__main__':
    main()
