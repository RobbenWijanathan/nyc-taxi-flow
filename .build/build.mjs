import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {createHash} from 'node:crypto';
const RUNTIME='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1130-87-0_26.1130.87.0_x64__3k8sg7r9htsxt/dependencies';
const SKILL=path.join(process.env.USERPROFILE,'.codex/plugins/cache/openai-primary-runtime/presentations/26.1130.10127/skills/presentations');
const {PresentationFile,FileBlob}=await import(pathToFileURL(RUNTIME+'/node/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'));
const {makeSpeakerNotesParagraphs,applyPresentationChartFont}=await import(pathToFileURL(SKILL+'/container_tools/artifact_tool_utils.mjs'));
const root=path.resolve('.'),tmp=path.join(root,'.build');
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
 const [ux,uw]=underlines[value];rect(s,'Template amber underline',ux,349,uw,48,'#F9CD86');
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
 const s=await template(10,'divider',11);
 text(s,'Section number','05',108,242,350,90,56,BOLD,true);
 text(s,'Title','Activity\nPatterns',108,365,1040,340,104,TITLE);
 rect(s,'Template amber underline',108,694,540,62,'#F9CD86');
 text(s,'Subtitle','When the city catches a cab',108,794,1000,60,23);
 text(s,'Population','11.58 million observed pickup records',108,868,1000,48,23,BOLD,true);
 notes(s,['Start with the city’s rhythm. These slides count records with valid pickup clocks, even when a later trip or fare check fails.','Observed pickups describe the supplied records. Duplicates, taxi supply and reporting completeness can affect the totals.'],['Project notebook, historical exploratory analysis, cells 11–18. Period: August 1–October 31, 2026. Valid pickup records: 11,578,807.']);
}
{
 const s=await template(8,'body',12);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'October picks up');
 text(s,'Panel heading','Mean observed pickups per day',108,422,1170,48,23);
 chart(s,'bar',{position:{left:108,top:485,width:1170,height:420},categories:['August','September','October'],series:[{name:'Mean daily pickups',values:d.monthly.map(x=>x.mean_daily),valuesFormatCode:'#,##0',fill:C.amber,points:[{idx:0,fill:C.amber},{idx:1,fill:C.orange},{idx:2,fill:C.burnt}]}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:0,max:160000,majorUnit:40000,numberFormatCode:'0,"k"'},dataLabels:lbl('0.0,"k"')});
 text(s,'Change value','+30.9%',1370,525,440,100,56,BOLD,true,C.burnt);
 text(s,'Change explanation','October vs August\nin daily pickup records',1370,657,440,110,23);
 footer(s,'Source: Project analysis, Aug–Oct 2026. Valid pickup records (n=11,578,807). Daily means account for month length. Reporting and taxi supply may vary.');
 notes(s,['September adds roughly 21,565 observed pickups per day relative to August. October adds a further 11,640.','This is a three-month comparison of recorded activity. The data cannot separate rider demand from reporting changes or taxi supply.'],['Notebook cell 14, saved finding and daily activity calculation. Verified against supplied Parquet files using the notebook’s valid pickup rule.','Daily means: August 107,635.5806; September 129,200.8667; October 140,841.2258. Relative change: 30.8501%, displayed as +30.9%.']);
}
{
 const s=await template(8,'body',13);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'Thursday, 6 p.m.','The busiest average weekday-hour: 10,476 observed pickups');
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
 const s=await template(8,'body',14);kicker(s,'05  ACTIVITY PATTERNS');heading(s,'Eight zones, 27.7%','Upper East Side South leads the pickup ranking');
 const hs=[...d.hotspots].reverse();
 chart(s,'bar',{position:{left:108,top:478,width:1700,height:435},categories:hs.map(x=>x.zone==='Penn Station/Madison Sq West'?'Penn Station / Madison Sq W':x.zone),series:[{name:'Observed pickups',values:hs.map(x=>x.pickups),valuesFormatCode:'#,##0',fill:C.amber,points:[{idx:7,fill:C.burnt}]}],barOptions:{direction:'bar',grouping:'clustered',gapWidth:50},hasLegend:false,xAxis:{...axis,majorGridlines:null,textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}},yAxis:{...axis,min:0,max:600000,majorUnit:100000,numberFormatCode:'0,"k"'},dataLabels:{...lbl('#,##0'),textStyle:{fontSize:'19pt',typeface:BODY,fill:C.ink}}});
 footer(s,'Source: Project analysis, Aug–Oct 2026. Top eight named zones, ranked by observed pickups. Their share uses all 11,578,807 valid pickups. Volume is not pickup density.');
 notes(s,['The leading zone contributes 4.35% of all observed pickups. JFK ranks second, just ahead of Midtown Center.','These eight named zones account for 3,207,187 pickups, or 27.6988% of all valid pickup records. The ranking measures volume, without adjusting for zone area, taxi availability or reporting coverage.'],['Notebook cell 18, pickup hotspots. The top eight zone IDs, labels, counts and all-pickup denominator match a direct aggregation of the supplied Parquet files and taxi_zone_lookup.csv.']);
}
{
 const s=await template(10,'divider',15);
 text(s,'Section number','06',108,242,350,90,56,BOLD,true);
 text(s,'Title','Trip Insights\n& EDAs',108,365,1130,340,104,TITLE);
 rect(s,'Template amber underline',108,694,540,62,'#F9CD86');
 text(s,'Subtitle','What changes from one ride to the next?',108,794,1100,60,23);
 text(s,'Population','10.88 million accepted paid trips',108,868,1000,48,23,BOLD,true);
 notes(s,['Now change the question from how many pickups to what those trips look like. These comparisons use the accepted paid-trip population.','The notebook accepts plausible paid trips after checking pickup and drop-off times, duration, distance, speed, fare and recorded total charge.'],['Notebook historical EDA, cells 11–24. Accepted paid trips: 10,881,476 during August 1–October 31, 2026.']);
}
{
 const s=await template(8,'body',16);kicker(s,'06  TRIP INSIGHTS & EDAs');heading(s,'Airport rides go farther','Longer median distances go with higher recorded charges');
 const a=d.airport_project_medians;
 for(const [j,field,label,max,major,format] of [[0,'median_miles','Median distance (miles)',20,5,'0.0'],[1,'median_charge','Median recorded charge (USD)',100,25,'$0.00']]){
  const left=108+j*900;text(s,'Panel heading',label,left,483,790,48,23,BOLD,true);
  chart(s,'bar',{position:{left,top:553,width:790,height:334},categories:a.map(x=>x.category),series:[{name:label,values:a.map(x=>x[field]),valuesFormatCode:format,fill:C.amber,points:[{idx:0,fill:C.burnt},{idx:1,fill:C.amber},{idx:2,fill:C.muted}]}],hasLegend:false,barOptions:{direction:'column',grouping:'clustered',gapWidth:90},xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:0,max,majorUnit:major,numberFormatCode:j?'$0':'0'},dataLabels:{...lbl(format),textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}}});
 }
 footer(s,'Source: Project analysis, Aug–Oct 2026. Accepted trips: JFK n=434,266; LaGuardia n=294,255; elsewhere n=10,152,955. Routes and distances differ across groups.');
 notes(s,['At JFK, the median recorded charge is $88.46, compared with $23.72 outside JFK and LaGuardia pickup zones. This is a comparison of different trip mixes.','Charges include fees and recorded tips, and exclude cash tips. The distance comparison does not isolate an airport pricing effect.'],['Notebook cell 20, airport trip mix and saved finding. Source population: 10,881,476 accepted paid trips. Spark approximate medians displayed as in the notebook: 17.0 / 9.4 / 1.9 miles and $88.46 / $70.76 / $23.72.','Independent exact median verification: 16.97 / 9.40 / 1.93 miles and identical median charges. Counts match the same acceptance rules.']);
}
{
 const s=await template(8,'body',17);kicker(s,'06  TRIP INSIGHTS & EDAs');heading(s,'Long rides, bigger share','10+ miles: 8.0% of trips and 21.3% of recorded charges');
 chart(s,'bar',{position:{left:108,top:480,width:1700,height:430},categories:['<1 mile','1–<3 miles','3–<10 miles','10+ miles'],series:[{name:'Share of accepted trips',values:d.distance.map(x=>x.trip_share),valuesFormatCode:'0.0%',fill:C.amber},{name:'Share of recorded charges',values:d.distance.map(x=>x.charge_share),valuesFormatCode:'0.0%',fill:C.burnt}],barOptions:{direction:'column',grouping:'clustered',gapWidth:90},hasLegend:true,legend:{position:'top',textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}},xAxis:{...axis,majorGridlines:null},yAxis:{...axis,min:0,max:.5,majorUnit:.1,numberFormatCode:'0%'},dataLabels:{...lbl('0.0%'),textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}}});
 footer(s,'Source: Project analysis, Aug–Oct 2026. Accepted paid trips (n=10,881,476). Charges include fees and recorded tips, exclude cash tips, and do not measure driver earnings.');
 notes(s,['The 10+ mile group has about 2.67 times the charge share of its trip share. Shorter rides account for more trips, while longer rides account for more passenger payments per trip.','The chart covers all accepted distance bands. We do not have driver costs, so this comparison cannot establish which rides are more profitable.'],['Notebook cell 22, distance and recorded-charge shares. Direct aggregation reproduces 869,996 accepted trips of 10+ miles and $73,027,057.15 in recorded charges.','All accepted trips: 10,881,476. All recorded charges: $342,357,959.74. Plotted values are fractional shares with percentage formatting. Distance intervals: [0.05,1), [1,3), [3,10), [10,100].']);
}
{
 const s=await template(8,'body',18);kicker(s,'06  TRIP INSIGHTS & EDAs');heading(s,'Same miles, more minutes','For weekday trips of 2–3 miles, the median nearly doubles');
 text(s,'Panel heading','Median trip duration (minutes)',108,483,1170,48,23);
 chart(s,'line',{position:{left:108,top:549,width:1170,height:352},categories:Array.from({length:24},(_,h)=>String(h).padStart(2,'0')),series:[{name:'Weekday',values:d.duration.filter(x=>!x.weekend).map(x=>x.median),line:{fill:C.amber,width:4},marker:{symbol:'none'},valuesFormatCode:'0.0'},{name:'Weekend',values:d.duration.filter(x=>x.weekend).map(x=>x.median),line:{fill:C.burnt,width:4},marker:{symbol:'none'},valuesFormatCode:'0.0'}],lineOptions:{smooth:false},hasLegend:true,legend:{position:'top',textStyle:{fontSize:'21pt',typeface:BODY,fill:C.ink}},xAxis:{...axis,majorGridlines:null,textStyle:{fontSize:'17pt',typeface:BODY,fill:C.ink}},yAxis:{...axis,min:0,max:25,majorUnit:5,numberFormatCode:'0'}});
 text(s,'Axis label','NYC pickup hour',510,912,600,32,18);
 text(s,'Early median','10.7 min',1400,515,400,98,56,BOLD,true,C.burnt);
 text(s,'Early median caption','Weekdays at 4 a.m.',1400,625,400,52,23);
 text(s,'Late median','20.8 min',1400,725,400,98,56,BOLD,true,C.burnt);
 text(s,'Late median caption','Weekdays at 11 a.m.',1400,835,400,52,23);
 footer(s,'Source: Project analysis, Aug–Oct 2026. Accepted trips from 2 to 3 miles, inclusive. Lines show medians. A distance band still includes different routes.');
 notes(s,['The slowest weekday median in this band occurs at 11 a.m., not the evening pickup peak shown earlier. Trip volume and ride time answer different questions.','The distance band narrows the comparison. Routes and traffic conditions can still differ, so the chart does not establish that pickup hour causes the duration change.'],['Notebook cell 24, duration by pickup hour and saved finding: weekday minimum 10.7 minutes at 04:00 and maximum 20.8 at 11:00.','Native hourly chart uses exact discrete medians independently recalculated from the supplied files with the notebook acceptance rules, for 2<=trip_distance<=3. The displayed one-decimal extremes match the notebook’s approximate median finding. No confidence or causal inference is shown.']);
}
for(const s of originals)p.delete(s.toSnapshot().aid);
await (await PresentationFile.exportPptx(p)).save(path.join(tmp,'new-sections.pptx'));
await fs.writeFile(path.join(tmp,'new-content.ndjson'),(await p.inspect({select:'$.slides[*]',include:['id','index','elements.id','elements.kind','elements.text','elements.position','elements.style','notes.text']})).ndjson);
console.log('Created',p.slides.items.length,'new slides',path.join(tmp,'new-sections.pptx'));
