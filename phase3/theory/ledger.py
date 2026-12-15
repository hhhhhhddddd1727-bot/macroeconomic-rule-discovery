"""Generate ignored, local T1 prediction inputs for independent numerical comparisons."""
from t1 import HOME, FEATURES, MATCH, fit, screen_rows, digest


def main():
    for manifest in ['T1_CODE.sha256','T1_SCREEN.sha256']:
        sha,name=(HOME/manifest).read_text().split()
        if digest(HOME/name)!=sha:
            raise ValueError(name+' lock mismatch')
    d,_=screen_rows()
    train=d[d.target<=2009]
    dev=d[d.target>=2010].copy()
    dev['candidate']=dev[FEATURES].to_numpy() @ fit(train)
    dev['matched']=dev[MATCH].to_numpy() @ fit(train,MATCH)
    dev['zero']=0
    dev['persist']=dev.inv-dev.cons
    dev['train_median']=train.actual.median()
    (HOME/'private').mkdir(exist_ok=True)
    dest=HOME/'private'/'t1_ledger.csv'
    dev[['iso3','target','actual','candidate','matched','zero','persist','train_median']].to_csv(
        dest,index=False,lineterminator='\n')
    print('T1 comparison inputs:',len(dev),'rows;',digest(dest))


if __name__=='__main__':
    main()
