import {build} from 'esbuild';
import {readFile,writeFile,unlink} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {File} from 'node:buffer';
const source=await readFile('src/RULPrototype.tsx','utf8');
await build({stdin:{contents:source+'\nexport {readCSVSample,evaluateTree,predict,metrics};',loader:'tsx',resolveDir:process.cwd()},bundle:true,platform:'node',format:'esm',jsx:'automatic',external:['react','react/jsx-runtime'],outfile:'.test-module.mjs'});
try {
 const m=await import('./.test-module.mjs?'+Date.now());
 const parse=async text=>m.readCSVSample(new File([text],'test.csv'),100);
 const quoted=await parse('Cycle_Index,note,RUL\r\n1,"a,b",99\r\n2,"line\nbreak",98\r\n');
 assert(quoted.matrix.some(r=>r.includes('a,b')));assert(quoted.matrix.some(r=>r.includes('line\nbreak')));
 const capped=await m.readCSVSample(new File(['a,b\n1,2\n3,4\n5,6\n'],'cap.csv'),2);
 assert.equal(capped.matrix.length,3);assert.equal(capped.sampled,true);
 const tree={nodeid:0,split:'x',split_condition:2,yes:1,no:2,missing:1,children:[{nodeid:1,leaf:3},{nodeid:2,leaf:7}]};
 assert.equal(m.evaluateTree(tree,{x:1}),3);assert.equal(m.evaluateTree(tree,{x:2}),7);assert.equal(m.evaluateTree(tree,{}),3);
 const model=JSON.parse(await readFile('models/nayeem-rul-xgboost.json','utf8'));
 const sample=await parse(await readFile('data/battery-rul-sample.csv','utf8'));const [headers,...records]=sample.matrix;
 assert.equal(records.length,80);assert.equal(model.trees.length,100);
 const predictions=records.map(r=>m.predict(model,Object.fromEntries(headers.map((h,i)=>[h,Number(r[i])]))));
 assert(predictions.every(x=>Number.isFinite(x)&&x>=0));assert(new Set(predictions).size>1);
 const perfect=m.metrics([1,2,3],[1,2,3]);assert.equal(perfect.rmse,0);assert.equal(perfect.mae,0);assert.equal(perfect.r2,1);
 console.log('PASS: quoted/multiline CSV, row cap, tree branching/missing path, 80 sample predictions and metric calculation. Software checks only; no independent predictive-validation claim.');
} finally {await unlink('.test-module.mjs');}
