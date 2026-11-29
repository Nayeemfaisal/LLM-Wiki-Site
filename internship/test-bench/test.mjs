import {parseCSV,analyse} from './analysis.mjs';
import {readFile,writeFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
const load=async p=>parseCSV(await readFile(new URL(p,import.meta.url),'utf8'));
const model=JSON.parse(await readFile(new URL('../csv-prototype/models/nayeem-rul-xgboost.json',import.meta.url),'utf8'));
const eis=analyse(await load('./examples/synthetic_eis.csv'),'eis');assert.equal(eis.structural_ready,true);assert.equal(eis.rows,5);
const duplicate=analyse(await load('./examples/eis_duplicate_frequency.csv'),'eis');assert.equal(duplicate.structural_ready,false);assert.equal(duplicate.duplicate_frequencies,1);
const ts=analyse(await load('./examples/synthetic_timeseries.csv'),'timeseries');assert.equal(ts.rows,6);assert(Math.abs(ts.current_a.mean+.75)<1e-12);assert(Math.abs(ts.voltage_v.mean-3.6666666666666665)<1e-12);
assert.throws(()=>analyse(parseCSV('frequency_hz,z_imag_ohm\n10,-.1'),'eis'),/Missing required/);
assert.throws(()=>analyse(parseCSV('time_s,current_a,voltage_v,temperature_c\n0,,3.7,25'),'timeseries'),/finite numbers/);
const nonfinite=analyse(parseCSV('frequency_hz,z_real_ohm,z_imag_ohm\n1,NaN,-.1'),'eis');assert.equal(nonfinite.structural_ready,false);
const synthetic=analyse(await load('../synthetic-data/processed_synthetic_battery_data.csv'),'rul',model);assert.equal(synthetic.rows,3093);assert.equal(synthetic.input_quality.negative_duration_rows,637);const filtered=analyse(await load('../synthetic-data/synthetic_cycles_nonnegative_times.csv'),'rul',model);assert.equal(filtered.rows,2456);assert.equal(filtered.input_quality.negative_duration_rows,0);assert(Number.isFinite(synthetic.predicted_rul_cycles.mean));
const sample=analyse(await load('../csv-prototype/data/battery-rul-sample.csv'),'rul',model);assert.equal(sample.rows,80);assert(Math.abs(sample.provided_target_comparison.rmse-2.03)<.01);
assert.throws(()=>analyse(awaitableFake(),'rul',model),/Missing required/);function awaitableFake(){return parseCSV('time_s,current_a\n0,1');}
const clean=r=>{const {plot,axes,...x}=r;return x;};
const output={recorded_date:'2026-11-29',purpose:'Reproducible software outputs; not new experimental or independent battery validation',cases:{synthetic_eis:clean(eis),duplicate_eis:clean(duplicate),synthetic_timeseries:clean(ts),archived_synthetic_cycles:clean(synthetic),nonnegative_duration_subset:clean(filtered),real_source_80_row_example:clean(sample)}};
await writeFile(new URL('./expected-results.json',import.meta.url),JSON.stringify(output,null,2)+'\n');
console.log('PASS: EIS valid/duplicate/nonfinite/missing column; time-series summary/blank rejection; 3,093 synthetic rows; 80 real-source example predictions.');
