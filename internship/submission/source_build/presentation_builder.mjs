import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const data=JSON.parse(await fs.readFile(root+'/source_build/slides.json','utf8'));
const pub=root+'/assets';
export async function buildBatch({presentation,input}){
 const p=presentation;
 async function img(s,file,x,y,w,h){const b=await fs.readFile(file);s.images.add({blob:b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength),contentType:"image/png",position:{left:x,top:y,width:w,height:h},fit:"contain"});}
 function tx(s,v,x,y,w,h,z=42,b=false,c='#111111'){let a=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});a.text=String(v);a.text.style={fontSize:z,typeface:'Arial',color:c,bold:b,autoFit:'none',insets:0,verticalAlignment:'top'};return a;}
 function line(s,x,y,w){s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:2},fill:'#CCCCCC',line:{fill:'none',width:0}});}
 function chart(s,categories,values,max,fmt){if(s.charts.items.length)return;s.charts.add('bar',{position:{left:90,top:295,width:900,height:390},categories,series:[{name:'RMSE (ohm)',values,fill:'#111111',points:values.map((_,i)=>({idx:i,fill:i===0?'#777777':'#111111'}))}],hasLegend:false,barOptions:{direction:'bar',grouping:'clustered',gapWidth:90},chartFill:'#FFFFFF',plotAreaFill:'#FFFFFF',xAxis:{textStyle:{fontSize:33,typeface:'Arial',fill:'#111111'},line:{fill:'none',width:0}},yAxis:{min:0,max,textStyle:{fontSize:29,typeface:'Arial',fill:'#111111'},numberFormatCode:fmt,majorGridlines:{fill:'#DDDDDD',width:1}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:fmt,textStyle:{fontSize:32,typeface:'Arial',bold:true,fill:'#111111'}}});}
 for(let idx=input.start;idx<input.end;idx++){
  const d=data[idx];const s=p.slides.add();s.size={width:1600,height:900};s.background.fill='#FFFFFF';
  tx(s,String(d.number).padStart(2,'0'),1240,620,300,230,210,true,'#EAEAEA');
  await img(s,pub+'/tha-logo.png',1260,28,250,65);
  if(d.kind!=='cover'){tx(s,d.title,90,110,1410,125,58,true);line(s,90,245,1420);}
  if(d.kind==='cover'){tx(s,'TH AUGSBURG\nRESEARCH INTERNSHIP',90,65,980,110,34,true);tx(s,d.title,90,240,1420,250,78,true);tx(s,d.sub,90,520,1400,120,44);tx(s,'16 June - 30 November 2026',90,690,1400,60,34);tx(s,'Nayeem Faisal / International Information Systems\nExaminer: Prof. Dr. rer. nat. Jana Görmer-Redding',90,770,1400,90,30);}
  else if(d.kind==='science'){d.equations.forEach((v,k)=>tx(s,v,90,285+k*65,1420,65,43,true));d.rows.forEach((a,k)=>{tx(s,a[0],90,510+k*115,355,70,34,true);tx(s,a[1],480,510+k*115,1020,110,35);});}
  else if(d.kind==='grid')d.items.forEach((a,k)=>{let x=90+(k%2)*750,y=280+Math.floor(k/2)*220;tx(s,a[0],x,y,665,65,40,true);tx(s,a[1],x,y+70,665,145,38);});
  else if(d.kind==='flow')d.steps.forEach((a,k)=>{let x=90+k*485;tx(s,String(k+1).padStart(2,'0'),x,285,420,70,52,true);tx(s,a[0],x,380,425,100,42,true);tx(s,a[1],x,500,425,245,40);});
  else if(d.kind==='metrics')d.metrics.forEach((a,k)=>{let x=90+(k%2)*750,y=300+Math.floor(k/2)*210;tx(s,a[0],x,y,680,95,k===3?62:82,true);tx(s,a[1],x,y+105,680,80,40);});
  else if(d.kind==='comparison'){
   if(d.chart==='cambridge')chart(s,['Baseline','Locked model'],[1.139026953,1.120030914],1.35,'0.000');else chart(s,['Baseline','Demo model'],[.009208604,.007976748],.011,'0.00000');
   d.rows.forEach((a,k)=>{tx(s,a[0],1040,295+k*145,455,52,35,true);tx(s,a[1],1040,350+k*145,455,100,34);});
  }else if(d.kind==='quality'){
   const rr=[['Cambridge','20,581 / 20,594',99.94],['Panasonic','31 / 33',93.94],['RADAR4KIT','66 / 456',14.47],['Stanford','182 / 182',100],['Molicell','101 / 101',100]];
   rr.forEach((a,k)=>{let y=285+k*86;tx(s,a[0],90,y,340,60,36,true);s.shapes.add({geometry:'rect',position:{left:450,top:y+8,width:600,height:36},fill:'#EEEEEE',line:{fill:'none',width:0}});s.shapes.add({geometry:'rect',position:{left:450,top:y+8,width:600*a[2]/100,height:36},fill:'#111111',line:{fill:'none',width:0}});tx(s,a[1],1110,y,400,60,36);});
  }else if(d.kind==='columns'){
   [d.left,d.right].forEach((a,k)=>{let x=90+k*750;tx(s,a[0],x,285,665,70,44,true);a.slice(1).forEach((v,j)=>tx(s,v,x,390+j*90,665,90,38));});
  }else if(d.kind==='table'){
   const xs=[90,570,1070],ws=[450,470,440];d.headers.forEach((v,k)=>tx(s,v,xs[k],285,ws[k],70,34,true));d.rows.forEach((r,k)=>{let y=385+k*86;line(s,90,y-14,1420);r.forEach((v,j)=>tx(s,v,xs[j],y,ws[j],80,34));});
  }else if(d.kind==='image'){
   await img(s,root+'/research_source/'+d.image,90,270,1420,405);tx(s,d.caption,90,685,1400,65,33);
  }else if(d.kind==='weeks'){
   d.items.forEach((a,k)=>{let y=280+k*245;tx(s,a.label,90,y,335,100,34,true);tx(s,a.title,460,y,1050,90,40,true);tx(s,a.deliverable,460,y+105,1020,115,36);tx(s,a.evidence,90,y+125,335,90,29);});
  }else if(d.kind==='timeline'){
   d.rows.forEach((a,k)=>{let y=280+k*73;tx(s,a[0],90,y,330,60,34,true);tx(s,a[1],450,y,1050,65,36);});
  }else if(d.kind==='closing'){
   d.rows.forEach((a,k)=>{let y=285+k*140;tx(s,a[0],90,y,375,100,38,true);tx(s,a[1],495,y,740,120,38);});await img(s,root+'/assets/website_qr.png',1265,300,245,245);tx(s,'WEBSITE',1265,565,250,60,28,true);
  }else {
   d.rows.forEach((a,k)=>{let y=285+k*150;tx(s,a[0],90,y,385,90,36,true);tx(s,a[1],500,y,990,125,40);});
  }
  if(d.bottom)tx(s,d.bottom,90,755,1400,90,32,true);
  const label='Evidence '+d.number+': '+d.sources.map(a=>a.split('/')[0]).filter((v,i,a)=>a.indexOf(v)===i).join(', ');
  let a=tx(s,label,90,850,1420,35,23,false,'#444444');a.text.get(label).link={uri:d.sourceURLs[0],isExternal:true};
  s.speakerNotes.text=(d.notes||'')+'\n\nSources:\n'+d.sourceURLs.join('\n')+'\nEvidence snapshot: public repository commit 4937f0dd4047d061ce1ea8367e8fd27e6dc23817, 28 October 2026.\n'+(d.kind==='weeks'?d.items.map(a=>a.scope).join('\n'):'');
 }
 return {slides:p.slides.items.length};
}
