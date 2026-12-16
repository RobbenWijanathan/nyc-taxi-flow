import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const RUNTIME='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies';
const SKILL=path.join(process.env.USERPROFILE,'.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations');
const {PresentationFile,FileBlob}=await import(pathToFileURL(RUNTIME+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const {makeSpeakerNotesParagraphs,applyPresentationChartFont}=await import(pathToFileURL(SKILL+'/container_tools/artifact_tool_utils.mjs'));
const root=path.resolve('.'),tmp=path.join(root,'.build');
const geo=JSON.parse(await fs.readFile(path.join(tmp,'geo-aggregates.json'),'utf8'));
const boundaries=JSON.parse(await fs.readFile(path.join(root,'dataset/taxi_zones.geojson'),'utf8'));
const source=path.join(process.env.USERPROFILE,'Downloads','NYC Taxi Flow .pptx');
const fontPolicy={basis:'reference',families:['Source Serif Pro','Source Serif Pro Bold','DM Serif Display','DM Serif Display Italics'],referencePath:source,referenceSha256:createHash('sha256').update(await fs.readFile(source)).digest('hex')};
await fs.writeFile(path.join(tmp,'font-policy.json'),JSON.stringify(fontPolicy,null,2));
const d=JSON.parse(await fs.readFile(path.join(tmp,'aggregates.json'),'utf8'));
const p=await PresentationFile.importPptx(await FileBlob.load(source));
const originals=[...p.slides.items];
const C={bg:'#EFEEE9',ink:'#1C1C1B',amber:'#FFA51F',orange:'#FF914D',burnt:'#CC4E00',muted:'#A99F91',grid:'#D4D0C8'};
const BODY='Source Serif Pro',BOLD='Source Serif Pro Bold',TITLE='DM Serif Display';
function text(s,name,value,x,y,w,h,size=23,font=BODY,bold=false,color=C.ink,align='left'){
 const a=s.shapes.add({geometry:'textbox',name,position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 a.text=value;a.text.style={fontSize:`${size}pt`,typeface:font,bold,color,alignment:align,verticalAlignment:'top',insets:0,autoFit:'none',wrap:'none',lineSpacing:1.0};return a;
}
function rect(s,name,x,y,w,h,fill,lineFill='none',lineWidth=0){return s.shapes.add({geometry:'rect',name,position:{left:x,top:y,width:w,height:h},fill,line:{fill:lineFill,width:lineWidth}})}
function notes(s,cues,sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources});}
async function template(index,kind,page){
 const s=originals[index].duplicate();s.moveTo(p.slides.items.length-1);
 const idx=p.slides.items.indexOf(s);const r=await p.inspect({select:`$.slides[${idx}].elements[*]`,include:['id','kind','text','position']});
 for(const e of r.records){
  const z=e.position||{};
  const furniture=(z.top<150 && z.width>1500)||(z.top>930 && z.left>1600)||(z.top>1000 && z.width>1800);
  const header=e.text==='NYC TAXI FLOW'||e.text==='AUGUST - OCTOBER 2026';
  const art=false; // Original divider artwork is restored verbatim during package assembly.
  if(furniture||header||art){
   if(e.text?.startsWith('SLIDE')){const o=p.resolve(e.id);o.text=`SLIDE ${page}`;o.name='Page number';o.position={...e.position,height:42};o.text.style={fontSize:'28pt',typeface:BOLD,bold:true,color:C.ink,alignment:'center',insets:0};}
   if(header){const o=p.resolve(e.id);o.position={...e.position,height:42};o.text.style={fontSize:'28pt',typeface:BOLD,bold:true,color:C.ink};}
  }else p.delete(e.id);
 }
 s.background.fill=C.bg;
 return s;
}
function footer(s,value){const a=text(s,'Source footnote',value,108,955,1470,44,10.5);a.text.style={italic:true,wrap:'square'};}
function kicker(s,section){text(s,'Section kicker',section,108,189,1500,40,23,BOLD,true);}
function heading(s,value,subtitle){
 const underlines={'October picks up':[830,330],'Thursday, 6 p.m.':[890,330],'Eight zones, 27.7%':[940,350],'Airport rides go farther':[1160,440],'Long rides, bigger share':[1200,440],'Same miles, more minutes':[1300,470]};
 const [ux,uw]=underlines[value]||[1100,470];rect(s,'Template amber underline',ux,349,uw,48,'#F9CD86');
 text(s,'Title',value,108,236,1720,174,104,TITLE);if(subtitle)text(s,'Subtitle',subtitle,108,420,1690,52,23);
}
function chart(s,type,config){
 // PowerPoint's embedded Excel data supports 15 significant digits.
 for(const series of config.series||[])series.values=series.values.map(v=>v===null?null:Number(v.toPrecision(14)));
 const a=s.charts.add(type,{chartFill:C.bg,chartLine:{fill:'none',width:0},plotAreaFill:C.bg,plotAreaLine:{fill:'none',width:0},...config});applyPresentationChartFont(a,{fontFamily:BODY});return a;
}
const axis={textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink},line:{fill:C.grid,width:1},majorGridlines:{fill:C.grid,width:1}};
const lbl=(code='0.0')=>({showValue:true,showSeriesName:false,showCategoryName:false,showLegendKey:false,showPercent:false,showBubbleSize:false,numberFormatCode:code,numberFormatSourceLinked:false,position:'outEnd',textStyle:{typeface:BODY,fontSize:'23pt',fill:C.ink}});

// 05 divider: reuse the template's closing artwork, header and bottom rail.
{
 const s=await template(10,'divider',1);
 text(s,'Section number','05',108,242,350,90,56,BOLD,true);
 text(s,'Title','Activity\nPatterns',108,365,1040,340,104,TITLE);
 rect(s,'Template amber underline',108,694,540,62,'#F9CD86');
 text(s,'Subtitle','When the city catches a cab',108,794,1000,60,23);
 text(s,'Population','11.58 million observed pickup records',108,868,1000,48,23,BOLD,true);
 notes(s,['Start with the city’s rhythm. These slides count records with valid pickup clocks, even when a later trip or fare check fails.','Observed pickups describe the supplied records. Duplicates, taxi supply and reporting completeness can affect the totals.'],['Project notebook, historical exploratory analysis, cells 11–18. Period: August 1–October 31, 2026. Valid pickup records: 11,578,807.']);
}
{
 const s=await template(8,'body',2);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'October picks up');
 text(s,'Panel heading','Mean observed pickups per day',108,422,1170,48,23);
 chart(s,'bar',{position:{left:108,top:485,width:1170,height:420},categories:['August','September','October'],series:[{name:'Mean daily pickups',values:d.monthly.map(x=>x.mean_daily),valuesFormatCode:'#,##0',fill:C.amber,points:[{idx:0,fill:C.amber},{idx:1,fill:C.orange},{idx:2,fill:C.burnt}]}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:0,max:160000,majorUnit:40000,numberFormatCode:'0,"k"'},dataLabels:lbl('0.0,"k"')});
 text(s,'Change value','+30.9%',1370,525,440,100,56,BOLD,true,C.burnt);
 text(s,'Change explanation','October vs August\nin daily pickup records',1370,657,440,110,23);
 footer(s,'Source: Project analysis, Aug–Oct 2026. Valid pickup records (n=11,578,807). Daily means account for month length. Reporting and taxi supply may vary.');
 notes(s,['September adds roughly 21,565 observed pickups per day relative to August. October adds a further 11,640.','This is a three-month comparison of recorded activity. The data cannot separate rider demand from reporting changes or taxi supply.'],['Notebook cell 14, saved finding and daily activity calculation. Verified against supplied Parquet files using the notebook’s valid pickup rule.','Daily means: August 107,635.5806; September 129,200.8667; October 140,841.2258. Relative change: 30.8501%, displayed as +30.9%.']);
}
{
 const s=await template(8,'body',3);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'Thursday, 6 p.m.','The busiest average weekday-hour: 10,476 observed pickups');
 const x0=312,y0=504,cw=54,ch=48,days=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday'];
 function mix(a,b,t){const aa=a.match(/\w\w/g).map(x=>parseInt(x,16)),bb=b.match(/\w\w/g).map(x=>parseInt(x,16));return '#'+aa.map((v,i)=>Math.round(v+(bb[i]-v)*t).toString(16).padStart(2,'0')).join('');}
 const max=11000;
 for(const r of d.heat){const t=Math.min(r.mean_pickups/max,1);const fill=t<.5?mix(C.bg.slice(1),C.amber.slice(1),t*2):mix(C.amber.slice(1),C.burnt.slice(1),(t-.5)*2);rect(s,`Heat cell ${days[r.weekday]} ${r.hour}:00, ${r.mean_pickups.toFixed(2)} mean pickups`,x0+r.hour*cw,y0+r.weekday*ch,cw-2,ch-2,fill);}
 days.forEach((v,i)=>text(s,'Weekday label',v,108,y0+i*ch+8,192,42,21));
 for(let h=0;h<24;h+=3)text(s,'Hour label',String(h).padStart(2,'0')+':00',x0+h*cw-12,862,100,36,18);
 text(s,'Axis label','NYC pickup hour',830,908,500,36,18);
 rect(s,'Peak Thursday 18:00',x0+18*cw-2,y0+3*ch-2,cw+2,ch+2,'none',C.ink,4);
 text(s,'Legend title','Mean pickups\nper date',1650,505,190,90,18);
 for(let i=0;i<80;i++){const t=1-i/79;const fill=t<.5?mix(C.bg.slice(1),C.amber.slice(1),t*2):mix(C.amber.slice(1),C.burnt.slice(1),(t-.5)*2);rect(s,'Heat legend',1650,625+i*2.7,28,3,fill);}
 text(s,'Legend maximum','11k',1692,612,120,36,18);text(s,'Legend midpoint','5.5k',1692,714,120,36,18);text(s,'Legend minimum','0',1692,820,120,36,18);
 footer(s,'Source: Project analysis, Aug–Oct 2026. All valid pickups. Each weekday-hour total is divided by the number of dates for that weekday. Outlined cell marks the peak.');
 notes(s,['The evening peak stands out across several weekdays. The outlined cell averages 10,475.6923 pickups across 13 Thursdays.','Weekend activity has a different shape. The three-month average smooths individual events and holidays, and clock time alone does not explain the causes.'],['Notebook cell 16, weekday-hour activity. Exact group counts and weekday date normalization independently verified against the supplied Parquet records.','Editable heatmap cells use a continuous background–amber–burnt scale from 0 to 11,000. Peak: Thursday 18:00, 136,184 / 13 = 10,475.6923.']);
}
{
 const s=await template(8,'body',4);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'Manhattan holds 87.4%','Share of pickups mapped to the five NYC boroughs');
 const b=geo.bounds,cos=Math.cos(40.7*Math.PI/180),mapH=475,mapW=(b[1]-b[0])*cos/(b[3]-b[2])*mapH;
 const left=190,top=475,scale=mapH/(b[3]-b[2]);
 const project=xy=>({x:left+(xy[0]-b[0])*cos*scale,y:top+(b[3]-xy[1])*scale});
 const counts=new Map(geo.zones.map(z=>[z.zone_id,z.pickups])),maximum=Math.max(...counts.values());
 function blend(a,b,t){const aa=a.slice(1).match(/../g).map(x=>parseInt(x,16)),bb=b.slice(1).match(/../g).map(x=>parseInt(x,16));return '#'+aa.map((v,i)=>Math.round(v+(bb[i]-v)*t).toString(16).padStart(2,'0')).join('');}
 function color(t){return t<.5?blend(C.bg,C.amber,t*2):blend(C.amber,C.burnt,(t-.5)*2);}
 for(const f of boundaries.features){
  if(!geo.boroughs.some(x=>x.borough===f.properties.borough))continue;
  const polys=f.geometry.type==='MultiPolygon'?f.geometry.coordinates:[f.geometry.coordinates];
  const all=polys.flatMap(poly=>poly.flatMap(ring=>ring.map(project)));
  const xmin=Math.min(...all.map(q=>q.x)),xmax=Math.max(...all.map(q=>q.x)),ymin=Math.min(...all.map(q=>q.y)),ymax=Math.max(...all.map(q=>q.y));
  const width=Math.max(.01,xmax-xmin),height=Math.max(.01,ymax-ymin);let commands=[];
  for(const poly of polys)for(const ring of poly){
   ring.forEach((pt,i)=>{const v=project(pt);commands.push(i===0?{moveTo:{x:v.x-xmin,y:v.y-ymin}}:{lineTo:{x:v.x-xmin,y:v.y-ymin}})});commands.push({close:{}});
  }
  const count=counts.get(f.properties.LocationID)||0;
  s.shapes.add({geometry:'custom',name:`Zone ${f.properties.LocationID}: ${f.properties.zone}, ${count} pickups`,position:{left:xmin,top:ymin,width,height},customPaths:[{width,height,commands}],fill:count?color(Math.log(count)/Math.log(maximum)):'#D8D3C9',line:{fill:C.bg,width:.45}});
 }
 for(const [name,x,y] of [['Manhattan',-73.98,40.79],['Bronx',-73.87,40.87],['Queens',-73.79,40.73],['Brooklyn',-73.96,40.63],['Staten Island',-74.15,40.57]]){
  const pt=project([x,y]);const w=name==='Staten Island'?165:140;
  rect(s,'Map label background',pt.x-w/2-3,pt.y-15,w+6,32,C.bg);
  text(s,'Borough label',name,pt.x-w/2,pt.y-15,w,36,17,BODY,false,C.ink,'center');
 }
 text(s,'Panel heading','Pickups per zone',108,474,400,40,20,BODY);
 const lx=790,ly=565,lh=285;
 for(let i=0;i<100;i++)rect(s,'Log scale color legend',lx,ly+i*lh/100,22,lh/100+1,color(1-i/99));
 for(const count of [1,10,100,1000,10000,100000,maximum]){
  const y=ly+lh*(1-Math.log(count)/Math.log(maximum));
  const label=count===maximum?'504k':count>=1000?`${count/1000}k`:String(count);
  text(s,'Log scale tick',label,lx+33,y-12,100,32,16);
 }
 text(s,'Legend unit','Log scale',772,884,150,34,17);
 rect(s,'No recorded pickups legend',772,923,18,18,'#D8D3C9');text(s,'Zero legend','Zero pickups',802,916,180,32,15);
 const bs=[...geo.boroughs].reverse();
 chart(s,'bar',{position:{left:965,top:505,width:845,height:380},categories:bs.map(x=>x.borough),series:[{name:'Share of NYC-mapped pickups',values:bs.map(x=>x.share),valuesFormatCode:'0.00%',fill:C.amber,points:[{idx:4,fill:C.burnt}]}],barOptions:{direction:'bar',grouping:'clustered',gapWidth:90},hasLegend:false,xAxis:{...axis,majorGridlines:null,textStyle:{fontSize:'19pt',typeface:BODY,fill:C.ink}},yAxis:{...axis,min:0,max:1,majorUnit:.25,numberFormatCode:'0%'},dataLabels:{...lbl('0.00%'),textStyle:{fontSize:'19pt',typeface:BODY,fill:C.ink}}});
 text(s,'Mapped population','11,558,528 NYC-mapped pickups',1000,906,800,40,20);
 footer(s,'Source: Project EDA 6.3a, Aug–Oct 2026. NYC TLC boundaries. Coverage: 99.82% of valid pickups; 20,279 outside/unknown records excluded. Colors show volume per zone.');
}

{
 const s=await template(8,'body',5);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'Eight zones, 27.7%','Upper East Side South leads the pickup ranking');
 const hs=[...d.hotspots].reverse();
 chart(s,'bar',{position:{left:108,top:478,width:1700,height:435},categories:hs.map(x=>x.zone==='Penn Station/Madison Sq West'?'Penn Station / Madison Sq W':x.zone),series:[{name:'Observed pickups',values:hs.map(x=>x.pickups),valuesFormatCode:'#,##0',fill:C.amber,points:[{idx:7,fill:C.burnt}]}],barOptions:{direction:'bar',grouping:'clustered',gapWidth:50},hasLegend:false,xAxis:{...axis,majorGridlines:null,textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}},yAxis:{...axis,min:0,max:600000,majorUnit:100000,numberFormatCode:'0,"k"'},dataLabels:{...lbl('#,##0'),textStyle:{fontSize:'19pt',typeface:BODY,fill:C.ink}}});
 footer(s,'Source: Project analysis, Aug–Oct 2026. Top eight named zones, ranked by observed pickups. Their share uses all 11,578,807 valid pickups. Volume is not pickup density.');
 notes(s,['The leading zone contributes 4.35% of all observed pickups. JFK ranks second, just ahead of Midtown Center.','These eight named zones account for 3,207,187 pickups, or 27.6988% of all valid pickup records. The ranking measures volume, without adjusting for zone area, taxi availability or reporting coverage.'],['Notebook cell 18, pickup hotspots. The top eight zone IDs, labels, counts and all-pickup denominator match a direct aggregation of the supplied Parquet files and taxi_zone_lookup.csv.']);
}
{
 const s=await template(8,'body',6);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'Weekends shift the map','Brooklyn +107.1%, Manhattan +0.3% in mean daily pickups');
 const rs=[...geo.boroughs].sort((a,b)=>a.change-b.change);
 text(s,'Panel heading','Weekend change vs weekday',108,490,1000,45,23);
 chart(s,'bar',{position:{left:108,top:554,width:1040,height:350},categories:rs.map(x=>x.borough),series:[{name:'Relative change in daily pickups',values:rs.map(x=>x.change),valuesFormatCode:'+0.0%;-0.0%;0.0%',fill:C.amber,points:[{idx:4,fill:C.burnt}]}],barOptions:{direction:'bar',grouping:'clustered',gapWidth:70},hasLegend:false,xAxis:{...axis,majorGridlines:null,textStyle:{fontSize:'20pt',typeface:BODY,fill:C.ink}},yAxis:{...axis,min:0,max:1.3,majorUnit:.25,numberFormatCode:'0%'},dataLabels:{...lbl('+0.0%;-0.0%;0.0%'),textStyle:{fontSize:'20pt',typeface:BODY,fill:C.ink}}});
 text(s,'Panel heading','Mean pickups per date',1220,490,600,45,23,BOLD,true);
 const order=['Brooklyn','Bronx','Staten Island','Queens','Manhattan'];
 const values=[['Borough','Weekday','Weekend'],...order.map(name=>{const x=geo.boroughs.find(x=>x.borough===name);return[name,x.weekday_mean.toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1}),x.weekend_mean.toLocaleString('en-US',{minimumFractionDigits:1,maximumFractionDigits:1})]})];
 const t=s.tables.add({rows:6,columns:3,left:1220,top:550,width:590,height:330,columnWidths:[220,185,185],values});
 t.styleOptions={headerRow:false,bandedRows:false};t.borders.assign({fill:C.grid,width:.5,style:'solid'});
 for(let r=0;r<6;r++)for(let c=0;c<3;c++){
  const cell=t.getCell(r,c);cell.fill=r===0?'#E5E1D8':C.bg;cell.text.style={fontSize:'17pt',typeface:BODY,color:C.ink,bold:r===0,alignment:c?'right':'left',insets:8,verticalAlignment:'middle'};
 }
 footer(s,'Source: Project EDA 6.3b, Aug–Oct 2026. Valid NYC-mapped pickups. 65 weekday dates and 27 weekend dates. Each borough uses its own weekday mean as the baseline.');
}

{
 const s=await template(10,'divider',7);
 text(s,'Section number','06',108,242,350,90,56,BOLD,true);
 text(s,'Title','Trip Insights\n& EDAs',108,365,1130,340,104,TITLE);
 rect(s,'Template amber underline',108,694,540,62,'#F9CD86');
 text(s,'Subtitle','What changes from one ride to the next?',108,794,1100,60,23);
 text(s,'Population','10.88 million accepted paid trips',108,868,1000,48,23,BOLD,true);
 notes(s,['Now change the question from how many pickups to what those trips look like. These comparisons use the accepted paid-trip population.','The notebook accepts plausible paid trips after checking pickup and drop-off times, duration, distance, speed, fare and recorded total charge.'],['Notebook historical EDA, cells 11–24. Accepted paid trips: 10,881,476 during August 1–October 31, 2026.']);
}
{
 const s=await template(8,'body',8);kicker(s,'06  TRIP INSIGHTS & EDAs');heading(s,'Airport rides go farther','Longer median distances go with higher recorded charges');
 const a=d.airport_project_medians;
 for(const [j,field,label,max,major,format] of [[0,'median_miles','Median distance (miles)',20,5,'0.0'],[1,'median_charge','Median recorded charge (USD)',100,25,'$0.00']]){
  const left=108+j*900;text(s,'Panel heading',label,left,483,790,48,23,BOLD,true);
  chart(s,'bar',{position:{left,top:553,width:790,height:334},categories:a.map(x=>x.category),series:[{name:label,values:a.map(x=>x[field]),valuesFormatCode:format,fill:C.amber,points:[{idx:0,fill:C.burnt},{idx:1,fill:C.amber},{idx:2,fill:C.muted}]}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:0,max,majorUnit:major,numberFormatCode:j?'$0':'0'},dataLabels:{...lbl(format),textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}}});
 }
 footer(s,'Source: Project analysis, Aug–Oct 2026. Accepted trips: JFK n=434,266; LaGuardia n=294,255; elsewhere n=10,152,955. Routes and distances differ across groups.');
 notes(s,['At JFK, the median recorded charge is $88.46, compared with $23.72 outside JFK and LaGuardia pickup zones. This is a comparison of different trip mixes.','Charges include fees and recorded tips, and exclude cash tips. The distance comparison does not isolate an airport pricing effect.'],['Notebook cell 24, airport trip mix and saved finding. Source population: 10,881,476 accepted paid trips. Spark approximate medians displayed as in the notebook: 17.0 / 9.4 / 1.9 miles and $88.46 / $70.76 / $23.72.','Independent exact median verification: 16.97 / 9.40 / 1.93 miles and identical median charges. Counts match the same acceptance rules.']);
}
{
 const s=await template(8,'body',9);kicker(s,'06  TRIP INSIGHTS & EDAs');heading(s,'Long rides, bigger share','10+ miles: 8.0% of trips and 21.3% of recorded charges');
 chart(s,'bar',{position:{left:108,top:480,width:1700,height:430},categories:['<1 mile','1–<3 miles','3–<10 miles','10+ miles'],series:[{name:'Share of accepted trips',values:d.distance.map(x=>x.trip_share),valuesFormatCode:'0.0%',fill:C.amber},{name:'Share of recorded charges',values:d.distance.map(x=>x.charge_share),valuesFormatCode:'0.0%',fill:C.burnt}],barOptions:{direction:'column',grouping:'clustered',gapWidth:90},hasLegend:true,legend:{position:'top',textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}},xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:0,max:.5,majorUnit:.1,numberFormatCode:'0%'},dataLabels:{...lbl('0.0%'),textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}}});
 footer(s,'Source: Project analysis, Aug–Oct 2026. Accepted paid trips (n=10,881,476). Charges include fees and recorded tips, exclude cash tips, and do not measure driver earnings.');
 notes(s,['The 10+ mile group has about 2.67 times the charge share of its trip share. Shorter rides account for more trips, while longer rides account for more passenger payments per trip.','The chart covers all accepted distance bands. We do not have driver costs, so this comparison cannot establish which rides are more profitable.'],['Notebook cell 26, distance and recorded-charge shares. Direct aggregation reproduces 869,996 accepted trips of 10+ miles and $73,027,057.15 in recorded charges.','All accepted trips: 10,881,476. All recorded charges: $342,357,959.74. Plotted values are fractional shares with percentage formatting. Distance intervals: [0.05,1), [1,3), [3,10), [10,100].']);
}
{
 const s=await template(8,'body',10);kicker(s,'06  TRIP INSIGHTS & EDAs');heading(s,'Same miles, more minutes','For weekday trips of 2–3 miles, the median nearly doubles');
 text(s,'Panel heading','Median trip duration (minutes)',108,483,1170,48,23);
 chart(s,'line',{position:{left:108,top:549,width:1170,height:352},categories:Array.from({length:24},(_,h)=>String(h).padStart(2,'0')),series:[{name:'Weekday',values:d.duration.filter(x=>!x.weekend).map(x=>x.median),line:{fill:C.amber,width:4},marker:{symbol:'none'},valuesFormatCode:'0.0'},{name:'Weekend',values:d.duration.filter(x=>x.weekend).map(x=>x.median),line:{fill:C.burnt,width:4},marker:{symbol:'none'},valuesFormatCode:'0.0'}],lineOptions:{smooth:false},hasLegend:true,legend:{position:'top',textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}},xAxis:{...axis,majorGridlines:null,textStyle:{fontSize:'17pt',typeface:BODY,fill:C.ink}},yAxis:{...axis,min:0,max:25,majorUnit:5,numberFormatCode:'0'}});
 text(s,'Axis label','NYC pickup hour',510,912,600,32,18);
 text(s,'Early median','10.7 min',1400,515,400,98,56,BOLD,true,C.burnt);
 text(s,'Early median caption','Weekdays at 4 a.m.',1400,625,400,52,23);
 text(s,'Late median','20.8 min',1400,725,400,98,56,BOLD,true,C.burnt);
 text(s,'Late median caption','Weekdays at 11 a.m.',1400,835,400,52,23);
 footer(s,'Source: Project analysis, Aug–Oct 2026. Accepted trips from 2 to 3 miles, inclusive. Lines show medians. A distance band still includes different routes.');
 notes(s,['The slowest weekday median in this band occurs at 11 a.m., not the evening pickup peak shown earlier. Trip volume and ride time answer different questions.','The distance band narrows the comparison. Routes and traffic conditions can still differ, so the chart does not establish that pickup hour causes the duration change.'],['Notebook cell 28, duration by pickup hour and saved finding: weekday minimum 10.7 minutes at 04:00 and maximum 20.8 at 11:00.','Native hourly chart uses exact discrete medians independently recalculated from the supplied files with the notebook acceptance rules, for 2<=trip_distance<=3. The displayed one-decimal extremes match the notebook’s approximate median finding. No confidence or causal inference is shown.']);
}
const speakers=JSON.parse(await fs.readFile(path.join(tmp,'complete56/speakers-id.json'),'utf8'));
for(const v of speakers){
 const s=p.slides.items.filter(x=>!originals.includes(x))[v.slide-1];
 const section=(name,value)=>[{runs:[{run:name,style:{bold:true,fontSize:'12pt',typeface:'Source Serif Pro'}}]},{runs:[{run:value,style:{fontSize:'11pt',typeface:'Source Serif Pro'}}]}];
 s.speakerNotes.text=[...section('Pengingat',v.memory),...section('Yang ditunjukkan',v.visual),{runs:[{run:'Naskah',style:{bold:true}}]},...v.script.map(t=>({runs:[{run:t,style:{fontSize:'11pt',typeface:'Source Serif Pro'}}]})),...section('Transisi',v.transition),...section('Catatan penting',v.boundary),{runs:[]},{runs:[]},...section('Sources',v.sources)];
}
for(const s of originals)p.delete(s.toSnapshot().aid);
await (await PresentationFile.exportPptx(p)).save(path.join(tmp,'complete56/candidate.pptx'));
await fs.writeFile(path.join(tmp,'complete56/content.ndjson'),(await p.inspect({select:'$.slides[*]',include:['id','index','elements.id','elements.kind','elements.text','elements.position','elements.style','notes.text']})).ndjson);
console.log('Created',p.slides.items.length,'new slides',path.join(tmp,'complete56/candidate.pptx'));
