"""Show why different native encodings need not imply different numeric inputs."""
import argparse,hashlib,html,json,re,subprocess
from pathlib import Path
import pandas as pd
q=argparse.ArgumentParser()
q.add_argument('checkout',type=Path);q.add_argument('original_html',type=Path)
q.add_argument('collector_input',type=Path);q.add_argument('output',type=Path)
a=q.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
r=json.loads(subprocess.check_output(['git','-C',str(a.checkout),'show','ba8fc4830d88b2b956edf9c77605ab93212e6db0:results/metrics/results.json']))
rule=r'<th scope="row" class="pe-5">(\d{4}-\d{2}-\d{2})</th>\s*<td class="pe-5">([^<]*)</td>'
out={}
for series,expected in r['source_sha256'].items():
 b=(a.original_html/f'{series}.txt').read_bytes()
 assert sha(b)==expected
 old={}
 for t,v in re.findall(rule,b.decode()):
  v=html.unescape(v).strip().replace(',','')
  if v not in ('','.','NaN','–'):old[t]=float(v)
 assert len(old)>100
 csv_path=(a.collector_input/('claims.csv' if series in ('ICSA','CCSA') else f'{series}.csv'))
 d=pd.read_csv(csv_path,dtype={'observation_date':str}).dropna(subset=[series])
 new=dict(zip(d.observation_date,d[series]))
 common=set(old)&set(new)
 equal=sum(old[x]==new[x] for x in common)
 scored_common=[x for x in common if x<'2026-01-01']
 different=[x for x in sorted(scored_common) if old[x]!=new[x]]
 out[series]={'original_html_sha256':sha(b),'published_expected_sha_match':True,'replay_csv_sha256':sha(csv_path.read_bytes()),'original_numeric_rows':len(old),'replay_numeric_rows':len(new),'common_numeric_rows':len(common),'common_numeric_rows_equal':equal,'common_different_pre_2026_count':len(different),'first_different_pre_2026_dates':different[:10],'old_only':len(set(old)-set(new)),'replay_only':len(set(new)-set(old))}
a.output.write_text(json.dumps(out,indent=2)+'\n')
