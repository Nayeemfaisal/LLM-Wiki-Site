export const schemas={eis:['frequency_hz','z_real_ohm','z_imag_ohm'],timeseries:['time_s','current_a','voltage_v','temperature_c']};
export function parseCSV(text){
 const matrix=[];let row=[],cell='',quoted=false;
 for(let i=0;i<text.length;i++){const c=text[i];if(c==='"'){if(quoted&&text[i+1]==='"'){cell+='"';i++;}else quoted=!quoted;}else if(c===','&&!quoted){row.push(cell.trim());cell='';}else if((c==='\n'||c==='\r')&&!quoted){if(c==='\r'&&text[i+1]==='\n')i++;row.push(cell.trim());if(row.some(x=>x!==''))matrix.push(row);row=[];cell='';}else cell+=c;}
 if(quoted)throw Error('Unclosed quoted field.');if(cell||row.length){row.push(cell.trim());matrix.push(row);}if(matrix.length<2)throw Error('A header and at least one data row are required.');
 const headers=matrix.shift().map((h,i)=>h||`unnamed_${i}`);if(new Set(headers).size!==headers.length)throw Error('Duplicate column headers.');
 if(matrix.length>100000)throw Error('Use at most 100,000 rows in this review tool.');if(matrix.some(r=>r.length!==headers.length))throw Error('A row has a different number of fields from the header.');
 return {headers,rows:matrix.map(r=>Object.fromEntries(headers.map((h,i)=>[h,r[i]])))};
}
function num(v){return v===undefined||String(v).trim()===''?NaN:Number(v);}
function requireColumns(data,columns){const missing=columns.filter(x=>!data.headers.includes(x));if(missing.length)throw Error('Missing required columns: '+missing.join(', '));}
function stats(a){return {min:a.reduce((v,x)=>Math.min(v,x),Infinity),max:a.reduce((v,x)=>Math.max(v,x),-Infinity),mean:a.reduce((s,v)=>s+v,0)/a.length};}
export function treeValue(node,row){while(node.leaf===undefined){const v=row[node.split];const id=!Number.isFinite(v)?node.missing:v<node.split_condition?node.yes:node.no;node=node.children?.find(c=>c.nodeid===id);if(!node)throw Error('Invalid model tree.');}return node.leaf;}
export function analyse(data,mode,model){
 if(mode==='eis'){
  requireColumns(data,schemas.eis);const valid=data.rows.map(r=>schemas.eis.map(h=>num(r[h]))).filter(v=>v.every(Number.isFinite)&&v[0]>0);const f=valid.map(v=>v[0]);const duplicates=f.length-new Set(f).size;const ascending=f.every((x,i)=>!i||f[i-1]<x),descending=f.every((x,i)=>!i||f[i-1]>x);const invalid=data.rows.length-valid.length;
  return {mode,rows:data.rows.length,valid_rows:valid.length,invalid_rows:invalid,duplicate_frequencies:duplicates,frequency_order:ascending?'ascending':descending?'descending':'not_monotonic',structural_ready:valid.length>0&&invalid===0&&(ascending||descending),scope:'Structural EIS screening only; no KK test, DRT inversion or battery validation.',plot:valid.map(v=>[v[1],-v[2]]),axes:['Real impedance (ohm)','Negative imaginary impedance (ohm)']};
 }
 if(mode==='timeseries'){
  requireColumns(data,schemas.timeseries);const rows=data.rows.map(r=>Object.fromEntries(schemas.timeseries.map(h=>[h,num(r[h])])));if(rows.some(r=>Object.values(r).some(v=>!Number.isFinite(v))))throw Error('Time-series values must be finite numbers; blank values are not zero.');
  const time=rows.map(r=>r.time_s);return {mode,rows:rows.length,time_strictly_increasing:time.every((x,i)=>!i||time[i-1]<x),current_a:stats(rows.map(r=>r.current_a)),voltage_v:stats(rows.map(r=>r.voltage_v)),temperature_c:stats(rows.map(r=>r.temperature_c)),scope:'Local CSV summary. No RUL or EIS is inferred from this time series.',plot:rows.map(r=>[r.time_s,r.voltage_v]),axes:['Time (s)','Voltage (V)']};
 }
 if(mode==='rul'){
  if(!model)throw Error('Model is not loaded.');requireColumns(data,model.features);const predicted=data.rows.map(r=>{const x=Object.fromEntries(model.features.map(h=>[h,num(r[h])]));if(Object.values(x).some(v=>!Number.isFinite(v)))throw Error('All nine RUL input features must be finite numbers.');return Math.max(0,model.base_score+model.trees.reduce((s,t)=>s+treeValue(t,x),0));});
  const pairs=data.rows.map((r,i)=>[num(r.RUL),predicted[i]]).filter(v=>v.every(Number.isFinite));let fit=null;
  if(pairs.length>1){const mean=pairs.reduce((s,v)=>s+v[0],0)/pairs.length;const mse=pairs.reduce((s,v)=>s+(v[0]-v[1])**2,0)/pairs.length;const total=pairs.reduce((s,v)=>s+(v[0]-mean)**2,0);fit={rmse:Math.sqrt(mse),mae:pairs.reduce((s,v)=>s+Math.abs(v[0]-v[1]),0)/pairs.length,r2:total?1-mse*pairs.length/total:null};}
  const negativeDurationRows=data.rows.filter(r=>model.features.filter(h=>h.endsWith('(s)')).some(h=>num(r[h])<0)).length;return {mode,rows:data.rows.length,input_quality:{negative_duration_rows:negativeDurationRows,warning:negativeDurationRows?'Negative duration features present; use the audited subset or review these rows.':'No negative duration features detected; this is not complete physical validation.'},model_trees:model.trees.length,predicted_rul_cycles:stats(predicted),provided_target_comparison:fit,scope:'Thesis-origin XGBoost prototype. Metrics compare this file only; bundled examples do not establish unseen battery performance. Synthetic target labels are not experimental ground truth.',plot:data.rows.map((r,i)=>[num(r.Cycle_Index),predicted[i]]),axes:['Cycle index','Predicted RUL (cycles)']};
 }
 throw Error('Choose an input type.');
}
