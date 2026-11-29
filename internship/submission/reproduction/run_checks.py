"""Reproduce four synthetic EIS intake checks and the bundled CSV worker check.
Run with Python 3 from any directory. No network or third-party packages required.
"""
from pathlib import Path
import csv,json,importlib.util
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'research_source/demo-api-hpc'
OUT=Path(__file__).resolve().parent/'generated'
OUT.mkdir(exist_ok=True)
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
intake=module('intake',SRC/'eis_intake.py');worker=module('worker',SRC/'worker.py')
rows=list(csv.DictReader((SRC/'sample_eis.csv').open()));cols=list(rows[0])
cases={'original':(cols,rows),'duplicate_frequency':(cols,rows+[rows[0]]),'nonfinite_impedance':(cols,[dict(r,z_real_ohm='nan') if i==0 else r for i,r in enumerate(rows)]),'missing_column':([k for k in cols if k!='z_real_ohm'],[{k:v for k,v in r.items() if k!='z_real_ohm'} for r in rows])}
results=[]
for name,(fields,records) in cases.items():
 p=OUT/(name+'.csv')
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
 r=intake.inspect_eis_csv(p);expected=name=='original'
 assert r['drt_input_ready']==expected,(name,r)
 results.append({'case':name,'expected_structural_ready':expected,'observed_report':r})
summary=worker.summarize(SRC/'sample_battery.csv')
assert summary['rows']==6 and abs(summary['current_a']['mean']+.75)<1e-12
assert abs(summary['voltage_v']['mean']-3.6666666666666665)<1e-12
out={'purpose':'Synthetic software checks, separate from historical scientific validation','recorded_date':'2026-11-24','intake_cases':results,'worker_output':summary}
(OUT/'reproduced_checks.json').write_text(json.dumps(out,indent=2))
print('PASS: four structural intake cases and local worker outputs match the report.')
