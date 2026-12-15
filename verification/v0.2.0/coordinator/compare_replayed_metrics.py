"""Audit the archived release against a freshly replayed checkout, by JSON key."""
from pathlib import Path
import argparse, json, math, subprocess
A=argparse.ArgumentParser()
A.add_argument('checkout',type=Path)
A.add_argument('--revision',default='ba8fc4830d88b2b956edf9c77605ab93212e6db0')
A.add_argument('--output',type=Path)
args=A.parse_args()
root=args.checkout.resolve()
f={
 'initial_US_national':('results/metrics/results.json','build/reproduction/results.json'),
 'initial_US_real_time':('results/metrics/vintage_results.json','build/reproduction/vintage_results.json'),
 'initial_US_state':('results/metrics/state_results.json','build/reproduction/state_results.json'),
 'initial_US_division':('results/metrics/division_results.json','build/reproduction/division_results.json'),
 'initial_payroll':('results/metrics/extensions/payroll_outcome.json','build/audit/payroll/results.json'),
 'initial_WDI':('results/metrics/extensions/reserve_cover.json','src/extensions/alt/results.json'),
 'initial_IMF_BIS':('results/metrics/extensions/debt_service_growth.json','build/audit/credit/results.json'),
 'followup_A':('followup/phase2/results/us_discovery.json','followup/phase2/results/us_discovery.json'),
 'followup_B':('followup/phase2-duration/results/scores.json','followup/phase2-duration/results/scores.json'),
 'followup_C':('followup/phase2-flows/results/results.json','followup/phase2-flows/results/results.json'),
 'followup_D_main':('followup/phase2/results/vintage_d_replay.json','followup/phase2/results/vintage_d_replay.json'),
 'followup_D_independent':('followup/phase2-vintage-d/results.json','followup/phase2-vintage-d/results.json')}
def unpack(x,key='$'):
 if isinstance(x,list):
  for i,v in enumerate(x): yield from unpack(v,key+f'[{i}]')
 elif isinstance(x,dict):
  for k,v in x.items():yield from unpack(v,key+'.'+k)
 else:yield key,x
output={}
for tag,(archived,replayed) in f.items():
 raw=subprocess.check_output(['git','-C',str(root),'show',args.revision+':'+archived])
 old=dict(unpack(json.loads(raw)))
 new=dict(unpack(json.loads((root/replayed).read_text())))
 nums=[]; notclose=[]; other=[];missing=[]
 for k,u in old.items():
  if k not in new:
   missing.append(k)
   continue
  v=new[k]
  if type(u) in (int,float) and type(v) in (int,float):
   err=abs(u-v)
   nums.append((err,k,u,v))
   if not math.isclose(u,v,abs_tol=1e-9,rel_tol=1e-9):
    notclose.append((err,k,u,v))
  elif u!=v:
   other.append(k)
 output[tag]={'numeric_records':len(nums),'max_absolute_error_all_types_and_units':max(nums)[0] if nums else None,'largest_numeric_difference':max(nums) if nums else None,'numeric_not_close_1e_9':sorted(notclose,reverse=True),'other_value_changes_paths':other,'missing_paths':missing,'extra_paths':sorted(new.keys()-old.keys())}
result={'revision':args.revision,'status_note':'Supplied archival providers and original WDI sidecars used. This is execution of the published Python pipeline, not an independent language replication. Structural metadata changes reported separately from numerical mismatches.', 'results':output}
out=json.dumps(result,indent=2)+'\n'
if args.output: args.output.write_text(out)
else: print(out)
