"""Reproduce the 29 November source-data audit and nonnegative-duration subset.
Standard library only. Original archived CSV is read but never modified.
"""
from pathlib import Path
import csv,hashlib,json
ROOT=Path(__file__).resolve().parent
source=ROOT/'processed_synthetic_battery_data.csv'
with source.open(newline='') as f:rows=list(csv.DictReader(f))
columns=list(rows[0]);duration=[h for h in columns if h.endswith('(s)')]
keep=[r for r in rows if all(float(r[h])>=0 for h in duration)]
output=ROOT/'synthetic_cycles_nonnegative_times.csv'
with output.open('w',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=columns,lineterminator='\n');writer.writeheader();writer.writerows(keep)
audit={'audited_date':'2026-11-29','source_rows':len(rows),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'negative_duration_rows':len(rows)-len(keep),'negative_counts_by_column':{h:sum(float(r[h])<0 for r in rows) for h in duration},'derived_subset_rows':len(keep),'derived_subset_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'filter':'Retain rows whose six duration features (columns ending in (s)) are all nonnegative. Original leading index and other fields unchanged.','scope':'Mechanical cleaning demonstration, not a new historical result or complete physical validation. Original archived CSV is preserved unchanged.'}
(ROOT/'QUALITY_AUDIT.json').write_text(json.dumps(audit,indent=2)+'\n')
assert len(rows)==3093 and len(keep)==2456
print('PASS: 3,093 archived rows; 637 negative-duration rows; 2,456-row derived subset.')
