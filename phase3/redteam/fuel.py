"""Independent T2 eligibility and collinearity probe, not a substitute forecast."""
from datetime import date, timedelta
import csv
import json
from statistics import mean
from challenge import BASE, digest, require, save


def fuel_check():
    root = BASE/'theory'/'gasoline'
    lock = json.loads((root/'extract.json').read_text())
    def data(name):
        path = root/'private'/(name+'.csv')
        require(digest(path) == lock[name]['sha256'], 'Unexpected bounded EIA history')
        with path.open(newline='') as src:
            out = {}
            for r in csv.DictReader(src):
                when = date.fromisoformat(r.pop('date'))
                require(when not in out and 1993<=when.year<=2017, 'Out-of-scope date')
                out[when] = {k:int(v) for k,v in r.items() if v}
        return out
    retail,spot = data('retail'),data('spot')
    week = timedelta(days=7)
    ports = ['RGC','Y35NY']
    rows = []
    def prior(t,key):
        history = [spot.get(t-week+timedelta(days=i),{}).get(key) for i in range(5)]
        quotes = [x for x in history if x is not None]
        return mean(quotes) if len(quotes)>=3 else None
    for t in sorted(retail):
        if t.weekday()!=0 or not all('NUS' in retail.get(t-week*i,{}) for i in range(-1,5)):
            continue
        if not all(len(retail[day])==6 for day in [t,t-week]):
            continue
        if not all(prior(t-week*i,key) is not None for i in range(3) for key in ports):
            continue
        rows.append((t,*[prior(t,k)-retail[t]['NUS'] for k in ports]))
    dev = [r[0] for r in rows if r[0].year>=2003]
    gaps = sum(1 for prev,now in zip(dev,dev[1:]) if now-prev != week)
    entry = len(rows)-len(dev)
    redundancy = {key:all(abs(r[i]) == -r[i] for r in rows) for i,key in enumerate(ports,1)}
    require(entry < 400 and gaps>0 and all(redundancy.values()), 'Different feasibility conclusion')
    return {'initial_eligible_history':entry,'eligible_development_weeks':len(dev),
            'number_of_nonconsecutive_steps':gaps,
            'absolute_gap_is_negative_of_gap_on_every_eligible_row':redundancy,
            'diagnosis':'Two exact dependencies in every design including both signed and absolute bases. '
            'No primary model score or reserve access.'}


if __name__=='__main__':
    save('T2',fuel_check())
