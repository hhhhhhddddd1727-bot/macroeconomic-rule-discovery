"""B3: exact-rational reconstruction from the decimal development extract."""
from collections import Counter
import csv
from fractions import Fraction as F
from hashlib import sha256
from statistics import median
import pandas as pd
from challenge import BASE, HERE, digest, donor_test, losses, require, save, check_frame


def read_b3():
    fn = BASE/'data'/'private'/'weo_dev.csv'
    require(digest(fn) == '6bf4c7f756a80a045ededc5ab9a718aae36bcec4572984db987eaecc5dc78885',
            'WEO panel mismatch')
    rows = {}
    with fn.open(newline='') as f:
        for row in csv.DictReader(f):
            key = row['iso3'],int(row['year'])
            require(1980<=key[1]<=2012 and key not in rows and
                    sha256(('phase3:'+key[0]).encode()).digest()[0] >=64,'Unexpected support')
            rows[key] = row
    # Reconstruct monetary amounts in billions of domestic currency.
    debt, gap = {}, {}
    for k,u in rows.items():
        if u['ngdp_fy'] and F(u['ngdp_fy'])>0 and u['debt']:
            debt[k] = F(u['debt'])*F(u['ngdp_fy'])/100
    for k,b in debt.items():
        unit, t = k
        prev = unit,t-1
        row = rows[k]
        if not row['balance'] or prev not in debt:
            continue
        g = F(row['ngdp_fy'])
        flow = F(row['balance'])*g/100
        gap[k] = (b-debt[prev]+flow)*100/g
    tr, de, full = [], [], []
    for (unit,t),y in gap.items():
        if t < 1984 or not all((unit,t-j) in gap for j in range(1,4)):
            continue
        x = median((F(0),gap[unit,t-1],gap[unit,t-2]))
        full.append((unit,t,x,y))
        if t != 2003:
            (tr if t<=2002 else de).append((unit,t,x,y))
    return tr,de,full


def fit(rows):
    ratios = sorted((y/x,abs(x)) for _,_,x,y in rows if x)
    total = sum(w for _,w in ratios)
    acc = F(0)
    for q,w in ratios:
        if 2*(acc+w)>=total:
            # Exact subgradient test of the global LAD optimum.
            left = sum(v for r,v in ratios if r<q)
            right = sum(v for r,v in ratios if r>q)
            require(max(left,right)*2<=total,'Not a weighted median')
            return q
        acc+=w
    raise ValueError('Zero exposure')



def concentration(rows,beta,comparator):
    """Post-hoc decomposition; no changes to the fit or acceptance rules."""
    by_country = Counter()
    by_sign = {-1:[],0:[],1:[]}
    all_losses = []
    for u,year,m,y in rows:
        gain = abs(y-comparator*m) - abs(y-beta*m)
        by_country[u] += gain
        by_sign[int(m>0)-int(m<0)].append(gain)
        all_losses.append(gain)
    total = sum(all_losses)
    top = by_country.most_common(5)
    removed = {u for u,_ in top}
    n_left = len([1 for u,_,_,_ in rows if u not in removed])
    return {'by_sign':{str(k):{'n':len(gains),'gain':float(sum(gains)/len(gains)),
                                'net_share':float(sum(gains)/total)}
              for k,gains in by_sign.items()},
            'net_gain':float(total/len(rows)),
            'unit_wins_losses_ties':[sum(int(x>0)-int(x<0)==s for x in by_country.values())
                                     for s in (1,-1,0)],
            'top_five_unit_share':{u:float(v/total) for u,v in top},
            'top_five_total_share':float(sum(v for _,v in top)/total),
            'gain_excluding_top_five':float((total-sum(v for _,v in top))/n_left)}


def fiscal():
    tr,de,refit = read_b3()
    beta = fit(tr)
    w = Counter()
    for c,t,x,y in tr:
        w[c]+=abs(x)
    lower = []
    for t in sorted(set(r[1] for r in tr)):
        b = fit([r for r in tr if r[1]!=t])
        lower.append((t,float(b),float(sum(abs(y)-abs(y-b*x) for _,_,x,y in de)/len(de))))
    panel = pd.DataFrame([dict(unit=c, t=t-1, y=float(y), match=0., neutral=0.,
                             new=float(beta*x), active=bool(x)) for c,t,x,y in de])
    check_frame(panel, 2003, 2011)
    scores = losses(panel,1,False)
    report = BASE/'structural'/'fiscal'/'results'
    if (report/'decision.csv').exists():
        delta = float(beta)-pd.read_csv(report/'decision.csv').gamma.iloc[0]
        require(abs(delta)<1.e-10,'LAD mismatch')
    refit_b = fit(refit)
    refit_w = Counter()
    for u,t,x,y in refit:
        refit_w[u] += abs(x)
    refit_summary = {
        'scope':'1984–2012 (includes pre-designated 2003 bridge); no validation labels',
        'rows':len(refit), 'active':sum(bool(r[2]) for r in refit),
        'weighted_median':float(refit_b),
        'pivot':[[u,t] for u,t,x,y in refit if x and y/x==refit_b],
        'top_five_weight_share':{u:float(v/sum(refit_w.values())) for u,v in refit_w.most_common(5)},
        'excluding_largest_training_weight_slope':float(fit([r for r in refit if r[0] != refit_w.most_common()[0][0]]))}
    return {'pre_validation_refit':refit_summary,'training':len(tr), 'active_training':sum(bool(r[2]) for r in tr),
            'weighted_median':float(beta),
            'coefficient_pivot_units_and_target_years':[[u,t] for u,t,x,y in tr if x and y/x==beta],
            'versus_zero':concentration(de,beta,F(0)),
            'versus_unscaled':concentration(de,beta,F(1)),
            'excluding_largest_training_weight_slope':float(fit([r for r in tr if r[0] != w.most_common()[0][0]])),
            'top_five_weight_share':{k:float(v/sum(w.values())) for k,v in w.most_common(5)},
            'training_year_deletions_year_gamma_dev_gain':lower,
            'losses':scores, 'donor':donor_test(panel,False)}


if __name__=='__main__':
    require(digest(HERE/'fiscal_design.md') ==
            (HERE/'fiscal_design.sha256').read_text().split()[0], 'Design changed')
    save('B3',fiscal())
