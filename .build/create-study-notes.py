from pathlib import Path
import json,io,hashlib
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak,Image as RLImage,KeepTogether
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT,TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent.parent
TMP=ROOT/'tmp/pdfs';TMP.mkdir(parents=True,exist_ok=True)
OUT=ROOT/'output/pdf/NYC Taxi Flow - Sections 05-06 - Study Notes.pdf';OUT.parent.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/'.build/aggregates.json').read_text())
for name,file in [('Body','times.ttf'),('Bold','timesbd.ttf'),('Italic','timesi.ttf'),('Sans','arial.ttf'),('SansBold','arialbd.ttf')]:pdfmetrics.registerFont(TTFont(name,str(Path('C:/Windows/Fonts')/file)))
INK=colors.HexColor('#1C1C1B');AMBER=colors.HexColor('#FFA51F');BURNT=colors.HexColor('#CC4E00');PALE=colors.HexColor('#EFEEE9');GRAY=colors.HexColor('#66615A')
styles={
 'body':ParagraphStyle('body',fontName='Body',fontSize=10.5,leading=13.6,textColor=INK,spaceAfter=7),
 'small':ParagraphStyle('small',fontName='Body',fontSize=9.5,leading=12,textColor=INK,spaceAfter=5),
 'source':ParagraphStyle('source',fontName='Italic',fontSize=8.5,leading=11,textColor=GRAY,spaceAfter=0),
 'title':ParagraphStyle('title',fontName='Bold',fontSize=25,leading=27,textColor=INK,spaceAfter=10),
 'h':ParagraphStyle('h',fontName='SansBold',fontSize=11,leading=14,textColor=INK,spaceBefore=7,spaceAfter=5,keepWithNext=True),
 'formula':ParagraphStyle('formula',fontName='Sans',fontSize=10,leading=13.2,textColor=INK,spaceBefore=2,spaceAfter=8),
 'cell':ParagraphStyle('cell',fontName='Body',fontSize=9.5,leading=11.5,textColor=INK),
 'cellr':ParagraphStyle('cellr',fontName='Body',fontSize=9.5,leading=11.5,textColor=INK,alignment=TA_RIGHT),
 'th':ParagraphStyle('th',fontName='SansBold',fontSize=9,leading=11,textColor=INK),
 'thr':ParagraphStyle('thr',fontName='SansBold',fontSize=9,leading=11,textColor=INK,alignment=TA_RIGHT),
 'kicker':ParagraphStyle('kicker',fontName='SansBold',fontSize=9,leading=12,textColor=BURNT,spaceAfter=7),
}
story=[]
def p(t,style='body'):story.append(Paragraph(t,styles[style]))
def h(t):p(t,'h')
def formula(t):p(t,'formula')
def start(kicker,title):
 if story:story.append(PageBreak())
 p(kicker,'kicker');p(title,'title')
def table(headers,rows,widths,right=()):
 data=[[Paragraph(str(x),styles['thr' if i in right else 'th']) for i,x in enumerate(headers)]]
 for row in rows:data.append([Paragraph(str(x),styles['cellr' if i in right else 'cell']) for i,x in enumerate(row)])
 t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
 t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PALE),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,AMBER),('LINEBELOW',(0,1),(-1,-1),.3,colors.HexColor('#DAD6CE')),('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
 story.extend([t,Spacer(1,8)])
def figure(slide,box,caption):
 im=Image.open(ROOT/f'.build/final-previews/slide-{slide:02d}.png').convert('RGB').crop(box)
 buf=io.BytesIO();im.save(buf,format='PNG');buf.seek(0)
 w=516;ht=w*im.height/im.width
 story.extend([RLImage(buf,width=w,height=ht),Spacer(1,5)])
 p(caption,'source');story.append(Spacer(1,7))
def source(t):
 story.append(Spacer(1,3));p(t,'source')
def qa(q,a):
 story.append(KeepTogether([Paragraph(q,styles['h']),Paragraph(a,styles['body'])]))
def money(v):return '${:,.2f}'.format(v)

start('PRESENTATION PREPARATION','Activity patterns<br/>&amp; trip insights')
p('Study notes for Sections 05 and 06. August 1 - October 31, 2026. Corresponds to slides 11-18 in the completed presentation.','small')
h('One dataset, two populations')
table(['Population','Records','What it supports'],[
 ['Observed pickups','11,578,807','Activity by month, weekday-hour and pickup zone'],
 ['Accepted paid trips','10,881,476','Distance, duration and recorded-charge comparisons'],
],[159,92,265],right=(1,))
p('An observed pickup has a usable pickup clock in the selected period. It can still fail a later trip or charge check. Accepted trips also pass the project\'s plausibility rules. This is why the two sections use different totals. [S1]')
p('The unit is a <b>record</b>, not a unique passenger, person or vehicle. All displayed hours use New York local pickup time. The files contain records on all 92 dates, but that does not establish complete vendor reporting. Identical rows can remain. [S1]')
h('Follow the presentation in this order')
table(['Slide','Question to understand','Study page'],[
 ['11','Which records describe activity?','1'],
 ['12','How does a typical day change across months?','2'],
 ['13','Which weekday-hour is busiest on average?','3'],
 ['14','Where are pickups concentrated?','4'],
 ['15','Why does the trip-analysis population change?','8'],
 ['16','How do airport pickup groups differ?','5'],
 ['17','How do distance bands split trips and charges?','6'],
 ['18','How does duration change within a distance band?','7'],
],[42,412,62])
h('Use this with the embedded script')
p('The PPTX notes contain a short talk track, a visual cue and a transition for every slide. Rehearse from the memory cue first, then check the full script. Aim for roughly six minutes including short pauses; adjust to your own pace. Pages 9-10 prepare you for follow-up questions.','small')
source('Evidence key: [S1]-[S7] refer to the local source map on page 10. These notes describe the supplied project files, not an independent audit of the publisher\'s complete data.')

start('05  ACTIVITY PATTERNS - SLIDE 12','October picks up')
figure(12,(100,420,1810,915),'Actual slide exhibit. Bars show mean observed pickups per day; k means thousands. The zero baseline preserves the relative bar lengths.')
table(['Month, 2026','Dates','Valid pickup records','Mean per day'],[
 ['August','31','3,336,703','107,635.58'],['September','30','3,876,026','129,200.87'],['October','31','4,366,078','140,841.23'],
],[110,48,185,173],right=(1,2,3))
h('What the calculation does')
formula('Mean daily pickups = monthly valid pickup count / observed dates in that month')
formula('August-to-October change = (140,841.2258 / 107,635.5806 - 1) x 100 = <b>30.9%</b>')
p('Use the unrounded daily means for the calculation, then round the result. The slide labels 107.6k, 129.2k and 140.8k are shortened display values. Monthly totals alone would give September one fewer day to accumulate pickups. [S2]')
h('Why it matters, and what it leaves open')
p('The recorded level changes substantially within these three months: October averages about 33,206 more pickups per day than August. A single overall average would hide that change.')
p('Month-length normalization does not adjust for the mix of weekdays, holidays, taxi supply or reporting coverage. The files do not isolate rider demand. Three months in one year also cannot establish a recurring seasonal pattern or a long-term growth trend.')
source('[S2] Notebook historical EDA 6.1 and its saved finding. Daily means and counts independently checked against the supplied Parquet files using the project\'s valid-pickup rule.')

start('05  ACTIVITY PATTERNS - SLIDE 13','A typical week has a rhythm')
figure(13,(100,495,1840,901),'Actual slide heatmap. Rows are weekdays; columns are New York local pickup hours. The continuous color scale runs from 0 to 11,000 mean pickups per date. The outlined cell is Thursday at 18:00.')
h('How to read one square')
p('A square represents the average number of valid pickup records during that one-hour slot on dates with that weekday. The Thursday 18:00 square covers 18:00-18:59 on each Thursday, across all pickup zones. It is not a three-month total, a percentage, or a count from one particular Thursday. [S3]')
formula('Mean for weekday w and hour h = pickups in that weekday-hour / number of observed dates with weekday w')
formula('Thursday 18:00 = 136,184 pickups / 13 Thursdays = 10,475.69, shown as <b>10,476</b>')
h('Why normalize by dates?')
p('The 92-day period contains 14 Saturdays and 13 of every other weekday. Comparing raw weekday-hour totals would give Saturday an extra date. Dividing by dates makes the calendar exposure comparable. It does not correct differences in how completely each date was reported.')
h('What stands out')
p('Several weekday evenings show high observed activity, and the Thursday 18:00 cell is the largest mean. Weekend rows have a different shape, including stronger activity around midnight than several weekday rows. The three-month average smooths individual events and holidays.')
p('The chart locates the pattern in time. It does not tell us trip purpose, prove a commuting explanation, or show that roads were most congested at this hour. That would require other measures and a different comparison.')
source('[S3] Notebook historical EDA 6.2. Verified weekday-hour counts and date denominators; 168 weekday-hour combinations are represented.')

start('05  ACTIVITY PATTERNS - SLIDE 14','Eight zones account for 27.7%')
figure(14,(100,478,1810,915),'Actual slide ranking. Bar length and labels represent observed pickup records, not density. The dark bar marks the leading zone.')
rows=[]
for i,z in enumerate(D['hotspots'],1):rows.append([str(i),z['zone'],f"{z['pickups']:,}",f"{z['share']*100:.2f}%"])
table(['Rank','Pickup zone','Pickups','Share of all valid pickups'],rows,[44,249,96,127],right=(0,2,3))
formula('Combined share = 3,207,187 / 11,578,807 x 100 = <b>27.7%</b>')
p('The ranking considers named pickup zones with IDs 1-263. The share denominator includes <b>all</b> valid pickup records, including records outside that ranked set. Upper East Side South leads with 504,013 records; JFK is slightly ahead of Midtown Center. [S4]')
p('This concentration helps identify locations worth examining more closely. It does not establish pickups per square mile, taxi availability, waiting time, or unmet demand. Zone area and reporting coverage differ. A pickup ranking alone cannot identify the most profitable place for a driver to wait.')
source('[S4] Notebook historical EDA 6.3 and taxi_zone_lookup.csv. Zone shares use unrounded counts; the displayed shares round independently.')

start('06  TRIP INSIGHTS & EDAs - SLIDES 15-16','Airport pickups have a different mix')
figure(16,(100,483,1810,895),'Actual slide exhibits. Both panels use the same pickup groups and colors. Left: median miles. Right: median recorded charge in USD. Each vertical scale starts at zero.')
table(['Pickup group','Accepted trips','Median miles','Median charge'],[
 ['JFK, zone 132','434,266','17.0','$88.46'],['LaGuardia, zone 138','294,255','9.4','$70.76'],['Other pickup zones','10,152,955','1.9','$23.72'],
],[160,121,107,128],right=(1,2,3))
p('Slide 15 changes the population to 10,881,476 accepted paid trips. For slide 16, the pickup zone defines each group. A ride ending at an airport is not automatically an airport pickup. "Other zones" means outside these two pickup IDs; it is not a guarantee of a non-airport trip. [S1, S5]')
h('What the medians show')
p('JFK has the highest median distance and recorded charge; LaGuardia is in between; other pickup zones have the lowest medians. A median is a middle value, so unusually long or expensive trips have less influence on it than on a mean.')
p('The two medians in a row need not come from the same individual trip. Dividing the group\'s median charge by its median distance would not calculate the median charge per mile. That would require a rate calculated for each trip first.')
h('Keep the comparison honest')
p('Different routes and distances occur in each group. The chart does not isolate an airport pricing or surcharge effect. Recorded charges include fees and recorded tips, exclude cash tips, and do not measure driver take-home pay. These medians also do not show each group\'s total charges.')
source('[S5] Notebook historical EDA 6.4. The slide preserves its displayed approximate medians. Separate verification found discrete median distances of 16.97, 9.40 and 1.93 miles, which agree at one decimal place.')

start('06  TRIP INSIGHTS & EDAs - SLIDE 17','Long rides carry more charge share')
figure(17,(100,480,1810,915),'Actual slide grouped bars. Amber: share of accepted trip records. Burnt orange: share of recorded charges. The shared percentage scale makes the two shares comparable.')
rows=[]
labels=['0.05 to <1 mile','1 to <3 miles','3 to <10 miles','10 to 100 miles']
for label,r in zip(labels,D['distance']):rows.append([label,f"{r['trips']:,}",f"{r['trip_share']*100:.1f}%",f"{r['charge_share']*100:.1f}%"])
table(['Distance band','Accepted trips','Trip share','Charge share'],rows,[164,128,112,112],right=(1,2,3))
formula('Trip share = band trip count / 10,881,476')
formula('Charge share = band sum of total_amount / $342,357,959.74')
p('For the 10+ mile band, 869,996 trips account for $73,027,057.15 in recorded charges: 8.0% of trips and 21.3% of charges. The band\'s charge share exceeds its trip share by about <b>13.3 percentage points</b>. All four unrounded shares sum to 100% within each series. Rounded charge shares add to 100.1%. [S6]')
h('Why it matters')
p('Trip frequency and payment contribution tell different stories. A small share of longer rides can account for a substantial share of recorded payments. Conversely, the 1 to &lt;3 mile band is the largest trip group, but its charge share is smaller than its trip share.')
p('A larger payment per trip does not establish better profit per hour or per mile. Trip costs, driver expenses, empty return journeys, waiting time and cash tips are unavailable here. The acceptance rules also exclude zero/negative and implausible charges, so this is a cleaned trip-mix comparison.')
source('[S6] Notebook historical EDA 6.5. Band boundaries use <1, <3 and <10, followed by 10+; the accepted-trip filter limits distance to 0.05-100 miles inclusive.')

start('06  TRIP INSIGHTS & EDAs - SLIDE 18','Similar distances, different durations')
figure(18,(100,483,1810,906),'Actual slide lines. X: New York pickup hour. Y: median minutes. Amber: Monday-Friday; burnt orange: Saturday-Sunday. The final slide shows medians without an uncertainty band.')
p('The comparison keeps accepted trips with <b>2 &lt;= distance &lt;= 3 miles</b>, inclusive. The verified subset contains 1,749,323 records: 1,200,910 on weekdays and 548,413 on weekends. It narrows distance variation while still allowing different routes and exact distances. [S7]')
table(['Weekday pickup hour','Records','Median duration','Middle 50% of durations'],[
 ['04:00-04:59','4,308','10.7 min','9.05-12.38 min'],['11:00-11:59','50,125','20.8 min','16.50-26.52 min'],
],[145,75,118,178],right=(1,2,3))
h('What the lines show')
p('The weekday median rises through the morning and stays elevated into the afternoon. Weekend medians are lower for much of the daytime, but higher overnight. The highlighted weekday medians nearly double between 04:00 and 11:00.')
p('The citywide pickup peak on slide 13 is Thursday at 18:00. This duration maximum is a pooled weekday median at 11:00 within the 2-3 mile subset. The populations and grouping differ, so their contrast is not a direct test of congestion.')
p('Each line pools individual trips in the corresponding hour and weekday/weekend group before taking the median. It does not average daily medians.','small')
h('Spread is different from uncertainty')
p('The notebook\'s shading shows the 25th-to-75th percentile range, or middle 50% of individual trips. It is not a confidence interval around the median. The table gives exact discrete verification quartiles; the notebook uses approximate percentiles. Neither display controls for route, zone, weather or traffic. Time of day alone cannot be assigned a causal effect.')
source('[S7] Notebook historical EDA 6.6 and the independently verified duration aggregates used to build the native slide line chart. The displayed weekday extrema match the notebook\'s one-decimal finding.')

start('METHODS AND DEFINITIONS','How the analysis is built')
h('The records behind both sections')
p('The project replays three monthly Parquet files through Spark processing, joins pickup-zone names and then analyzes historical records. Spark is the processing engine; Parquet is the input file format. These sections are descriptive EDA: exploratory data analysis. Aggregation reduces trip rows to counts, sums, averages or percentiles for a defined group. The charts use the qualifying records, not a small sample. [S1]')
table(['Accepted-trip check','Project rule'],[
 ['Pickup clock','Usable timestamp in August-October 2026; reject ambiguous daylight-saving clocks'],
 ['Drop-off and duration','Nonmissing, unambiguous drop-off; elapsed duration from 1 to 180 minutes'],
 ['Distance and speed','0.05-100 miles; implied speed at most 80 mph; exclude NaN distance'],
 ['Charges','Fare $0.01-$500 and recorded total $0.01-$1,000; exclude NaN charges'],
],[150,366])
formula('Duration (minutes) = (drop-off UTC seconds - pickup UTC seconds) / 60')
formula('Implied speed (mph) = trip distance x 60 / duration in minutes')
p('UTC provides a shared time reference; NaN means "not a number". Clock displays use New York local time. Duration uses converted instants to account for time-zone offsets. "Accepted paid trip" labels records passing the project\'s positive-charge plausibility rules, without independently verifying settlement. Invalid passenger counts alone do not reject a trip. [S1]','small')
h('Reconcile the totals')
p('Raw rows: <b>11,578,854</b>. Invalid pickup clocks: <b>47</b>. Valid pickup records: <b>11,578,807</b>. Accepted trips: <b>10,881,476</b>. Thus 697,331 records have a valid pickup clock but fail a later check. All rejected rows, including invalid pickups, total 697,378. First-failing rules assign the rejection reason. [S1]','small')
h('Mean, median and percentile')
p('A mean adds values and divides by their count. A median describes the middle of an ordered distribution. A percentile identifies a position in that distribution. Illustrative values 10, 12 and 40 have mean 20.7 and median 12; this is a teaching example, not project data.','small')
p('The notebook uses <font face="Sans">percentile_approx(..., 10000)</font> for medians and quartiles. The airport slide retains its rounded medians. The final duration slide uses independently checked exact discrete medians, selecting an observed value at the percentile rank; its one-decimal extrema agree with the notebook. Approximation and display rounding explain small differences. [S5, S7]','small')
source('[S1] Notebook configuration/stream cleaning and historical EDA introduction; dataset/README.md. Duplicate rows remain: stream checkpointing tracks ingested files, not unique trips. Plausibility filters can remove genuine extreme trips as well as bad records.')

start('AUDIENCE AND LECTURER Q&amp;A','Answers you can give clearly')
qa('Did demand rise by 30.9%?','Recorded mean daily pickups rose by 30.9% from August to October in these files. We cannot separate changes in rider demand, taxi supply and reporting. I would use the phrase "recorded activity". [S2]')
qa('Is Thursday evening always the busiest time?','Thursday 18:00 has the largest mean across this three-month window. It does not have to be the busiest slot on every individual date, in every zone, or in another season. [S3]')
qa('Why are the two population totals different?','Activity only needs a usable pickup clock. Trip comparisons also require plausible drop-off times, duration, distance, speed and charges. A record can contribute to activity while failing those later checks. [S1]')
qa('Does the top zone have the most unmet demand?','The ranking measures observed pickups. It does not observe people who could not get a taxi, and it does not adjust for zone size or taxi availability. We would need more measures to answer that. [S4]')
qa('Do airports charge more for the same ride?','This comparison does not hold the ride constant. Airport pickup groups have different routes and distances. To isolate a pricing effect, we would need comparable trips and the relevant rate and fee information. [S5]')
qa('Should drivers target long rides to earn more?','Long rides have a larger share of recorded passenger charges. We do not have the costs, empty travel and waiting time needed to estimate profit or earnings per hour, so that recommendation is unsupported. [S6]')
qa('Does 11 a.m. cause rides to take longer?','We observe longer weekday medians at that hour in the 2-3 mile subset. Different routes, zones and traffic conditions remain mixed together. This is an association, not a controlled causal comparison. [S7]')
qa('Does this represent all New York transport?','It describes supplied yellow-taxi records for August-October 2026. It does not include every transport mode or establish complete taxi reporting. It also counts records rather than unique passengers. [S1]')
qa('What would you check next?','For an explanation, I would compare the same origin-destination pairs across hours and add relevant context. For a trend, I would compare matched calendar periods across more months and years. Those are proposed analyses, not completed findings.')
source('When asked about something unmeasured, a clear answer is: "We did not calculate that here. This chart measures X; answering Y would need Z." Then name the missing measure.')

start('TECHNICAL FOLLOW-UPS AND SOURCES','Keep the denominators straight')
qa('What does the 2.67 share ratio mean?','For 10+ mile trips, unrounded charge share / trip share is about 2.67. Algebraically, this equals their mean recorded charge per trip / the overall mean: $83.94 / $31.46. It is a comparison with the overall average, not a profit measure. [S6]')
qa('Why not call the 13.3-point gap a 13.3% increase?','A percentage-point gap subtracts two shares: 21.3% - 8.0% = 13.3 points. A relative increase instead divides the difference by a baseline. Always name the denominator. [S6]')
qa('Can the middle 50% band show whether an effect is significant?','No. It describes the spread of individual trip durations, not uncertainty in an estimated median. These sections do not report confidence intervals, p-values or a significance test. [S7]')
qa('Are the cleaning cutoffs proof a record is correct?','No. They define a plausible analysis population. Bad records may survive, and genuine extremes may be excluded. Duplicate rows and incomplete reporting can also affect results. [S1]')
qa('Why do some distance boundaries look different?','The share chart uses nonoverlapping bands: <1, 1 to <3, 3 to <10, and 10+ miles. The duration subset includes both 2 and 3 miles. A trip of exactly 3 miles therefore enters the duration subset and the 3 to <10 share band. [S6, S7]')
h('Local source map')
table(['Key','Project evidence'],[
 ['S1','notebooks/nyc_yellow_taxi_2026.ipynb: configuration, streaming ETL and historical EDA introduction (cells 6, 8, 11-12). dataset/README.md: coverage, totals and limits.'],
 ['S2','Same notebook, EDA 6.1 (cell 14): daily counts, trailing seven-day mean and monthly daily averages.'],
 ['S3','EDA 6.2 (cell 16): weekday-hour counts divided by weekday dates.'],
 ['S4','EDA 6.3 (cell 18), plus dataset/taxi_zone_lookup.csv: zone ranking and shares.'],
 ['S5','EDA 6.4 (cell 20): JFK/LaGuardia/other pickup-group medians.'],
 ['S6','EDA 6.5 (cell 22): distance-band trip counts and summed total_amount.'],
 ['S7','EDA 6.6 (cell 24): duration medians and quartiles by hour and weekend indicator.'],
],[34,482])
p('Cell locators are zero-based JSON notebook indices. Source data: dataset/yellow_tripdata_2026/yellow_tripdata_2026-08.parquet, -09.parquet and -10.parquet. Independent verification aggregates in .build/aggregates.json were created by .build/analyze.py; the completed PPTX notes and embedded chart workbooks retain their source details.','source')

def chrome(c,doc):
 c.saveState();c.setStrokeColor(AMBER);c.setLineWidth(2);c.line(48,753,564,753)
 c.setFont('SansBold',8);c.setFillColor(INK);c.drawString(48,764,'NYC TAXI FLOW')
 c.setFont('Sans',8);c.setFillColor(GRAY);c.drawRightString(564,764,'SECTIONS 05 AND 06')
 c.setStrokeColor(colors.HexColor('#DAD6CE'));c.setLineWidth(.4);c.line(48,38,564,38)
 c.setFont('Sans',8);c.drawString(48,25,'August-October 2026  /  Presentation study notes');c.drawRightString(564,25,str(doc.page));c.restoreState()

doc=SimpleDocTemplate(str(OUT),pagesize=(612,792),rightMargin=42,leftMargin=42,topMargin=64,bottomMargin=48,title='NYC Taxi Flow - Activity Patterns and Trip Insights',author='NYC Taxi Flow project',subject='Study notes for Sections 05 and 06')
doc.build(story,onFirstPage=chrome,onLaterPages=chrome)
r=PdfReader(OUT)
report={'path':str(OUT),'page_count':len(r.pages),'bytes':OUT.stat().st_size,'page_starts':[(i+1,(p.extract_text() or '')[:120].replace('\n',' / ')) for i,p in enumerate(r.pages)],'sha256':hashlib.sha256(OUT.read_bytes()).hexdigest()}
(TMP/'pdf-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
