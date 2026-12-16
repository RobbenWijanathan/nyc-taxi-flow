from pathlib import Path
from zipfile import ZipFile
import json,struct,csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,LogNorm
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch,Rectangle,Patch
from matplotlib import font_manager
from shapely.geometry import shape

root=Path.cwd();out=root/'reports/maps';out.mkdir(parents=True,exist_ok=True)
assets=root/'.build/map-fonts';assets.mkdir(parents=True,exist_ok=True)
template=ZipFile(Path.home()/'Downloads'/'NYC Taxi Flow .pptx')
fonts={}
for role,part in [('title','font18'),('body','font20'),('bold','font17')]:
 raw=template.read('ppt/fonts/'+part+'.fntdata');size=struct.unpack('<I',raw[4:8])[0];payload=raw[-size:]
 assert payload[:4] in [b'\x00\x01\x00\x00',b'OTTO',b'ttcf'],(role,payload[:4])
 p=assets/(part+'.ttf');p.write_bytes(payload);font_manager.fontManager.addfont(str(p));fonts[role]=font_manager.FontProperties(fname=str(p))

geo=json.loads((root/'dataset/taxi_zones.geojson').read_text())
data=json.loads((root/'.build/geo-aggregates.json').read_text())
counts={x['zone_id']:x['pickups'] for x in data['zones']}
boroughs={x['borough'] for x in data['boroughs']}
features=[f for f in geo['features'] if f['properties']['borough'] in boroughs]
assert len(features)==262 and sum(counts.get(f['properties']['LocationID'],0) for f in features)==data['city']==11558528

BG='#EFEEE9';INK='#1C1C1B';AMBER='#FFA51F';BURNT='#CC4E00';ZERO='#D1CEC7'
cmap=LinearSegmentedColormap.from_list('taxi_heat',[BG,AMBER,BURNT])
norm=LogNorm(vmin=1,vmax=max(counts.values()))
plt.rcParams.update({'font.family':fonts['body'].get_name(),'text.color':INK,'figure.facecolor':BG,'savefig.facecolor':BG,'svg.fonttype':'none','axes.unicode_minus':False})
fig=plt.figure(figsize=(16,10),facecolor=BG)
city=fig.add_axes([.035,.15,.59,.67]);detail=fig.add_axes([.66,.16,.31,.66])
for ax in [city,detail]:
 ax.set_facecolor(BG);ax.set_aspect(1/np.cos(np.deg2rad(40.7)));ax.set_axis_off()

def paths(feature):
 g=feature['geometry'];polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
 for poly in polys:
  rings=[]
  for ring in poly:
   xy=np.array(ring);codes=np.full(len(xy),MPath.LINETO,dtype=np.uint8);codes[0]=MPath.MOVETO;codes[-1]=MPath.CLOSEPOLY;rings.append(MPath(xy,codes))
  yield MPath.make_compound_path(*rings)

for f in features:
 n=counts.get(f['properties']['LocationID'],0);color=cmap(norm(n)) if n else ZERO
 for j,path in enumerate(paths(f)):
  patch=PathPatch(path,facecolor=color,edgecolor=BG,linewidth=.33);patch.set_gid(f"zone-{f['properties']['LocationID']}-part-{j}");city.add_patch(patch)
  patch=PathPatch(path,facecolor=color,edgecolor=BG,linewidth=.48);patch.set_gid(f"detail-zone-{f['properties']['LocationID']}-part-{j}");detail.add_patch(patch)
city.set_xlim(-74.28,-73.67);city.set_ylim(40.475,40.935)
# A labelled zoom window makes the densely packed Manhattan zones legible.
zoom=(-74.028,-73.925,40.699,40.837)
city.add_patch(Rectangle((zoom[0],zoom[2]),zoom[1]-zoom[0],zoom[3]-zoom[2],fill=False,edgecolor=INK,linewidth=1.15,linestyle=(0,(4,3))))
detail.set_xlim(zoom[0],zoom[1]);detail.set_ylim(zoom[2],zoom[3])
for name,x,y in [('Bronx',-73.87,40.885),('Queens',-73.755,40.765),('Brooklyn',-73.972,40.61),('Staten Island',-74.16,40.57)]:
 city.text(x,y,name,ha='center',va='center',fontproperties=fonts['bold'],fontsize=14,bbox={'facecolor':BG,'edgecolor':'none','alpha':.9,'pad':3})
city.text(-74.038,40.828,'Manhattan',ha='right',fontproperties=fonts['bold'],fontsize=14,bbox={'facecolor':BG,'edgecolor':'none','alpha':.9,'pad':2})

def representative(zone):
 f=next(f for f in features if f['properties']['LocationID']==zone);pt=shape(f['geometry']).representative_point();return pt.x,pt.y
for zid,label,offset in [(132,'JFK Airport\n456,478 pickups',(66,-22)),(138,'LaGuardia',(56,22))]:
 city.annotate(label,xy=representative(zid),xytext=offset,textcoords='offset points',fontproperties=fonts['body'],fontsize=11,ha='left',va='center',bbox={'facecolor':BG,'edgecolor':'none','alpha':.95,'pad':3},arrowprops={'arrowstyle':'-','color':INK,'lw':.85},annotation_clip=False)

for zid,label,offset,align in [
 (237,'Upper East Side South\n504,013 pickups',(5,24),'left'),
 (161,'Midtown Center\n453,816 pickups',(-28,1),'right'),
 (186,'Penn Station /\nMadison Sq West\n357,860 pickups',(-30,-38),'right'),
]:
 detail.annotate(label,xy=representative(zid),xytext=offset,textcoords='offset points',fontproperties=fonts['body'],fontsize=10.8,ha=align,va='center',bbox={'facecolor':BG,'edgecolor':'none','alpha':.96,'pad':3},arrowprops={'arrowstyle':'-','color':INK,'lw':.9},annotation_clip=False)

fig.text(.045,.925,'NYC taxi-zone pickup heatmap',fontproperties=fonts['title'],fontsize=31)
fig.text(.045,.88,'Observed pickup records, August-October 2026',fontproperties=fonts['body'],fontsize=16)
fig.text(.68,.84,'Manhattan detail',fontproperties=fonts['bold'],fontsize=15)
fig.text(.68,.815,'Dashed window on the city map',fontproperties=fonts['body'],fontsize=11)

cbax=fig.add_axes([.12,.105,.46,.018]);cb=fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap=cmap),cax=cbax,orientation='horizontal')
cb.set_ticks([1,10,100,1000,10000,100000,504013]);cb.set_ticklabels(['1','10','100','1k','10k','100k','504k']);cb.ax.minorticks_off();cb.outline.set_visible(False)
for lab in cb.ax.get_xticklabels():lab.set_fontproperties(fonts['body']);lab.set_fontsize(11)
cb.set_label('Pickups per zone, logarithmic color scale',fontproperties=fonts['body'],fontsize=12,labelpad=7)
fig.legend(handles=[Patch(facecolor=ZERO,label='Zero observed pickups')],loc='lower right',bbox_to_anchor=(.94,.082),frameon=False,prop=fonts['body'])
fig.text(.045,.035,'11,558,528 mapped records across 262 NYC zones. Coverage: 99.82% of valid pickups; 20,279 outside/unknown records excluded.',fontproperties=fonts['body'],fontsize=10)
fig.text(.045,.013,'Source: supplied yellow-taxi records and NYC TLC zone boundaries. Colors show record counts per zone; zone area is not used as a denominator.',fontproperties=fonts['body'],fontsize=9.5)

fig.canvas.draw()
renderer=fig.canvas.get_renderer()
outside=[]
for ax in fig.axes:
 for label in ax.texts:
  bbox=label.get_window_extent(renderer)
  if bbox.x0<0 or bbox.x1>fig.bbox.width or bbox.y0<0 or bbox.y1>fig.bbox.height:outside.append(label.get_text())
assert not outside,outside
for ext in ['png','svg','pdf']:
 fig.savefig(out/('NYC Taxi Zone Pickup Heatmap.'+ext),dpi=240)
plt.close(fig)
with (out/'NYC Taxi Zone Pickup Counts.csv').open('w',newline='',encoding='utf-8') as file:
 writer=csv.writer(file);writer.writerow(['zone_id','zone','borough','observed_pickups','share_of_nyc_mapped_pickups'])
 for f in sorted(features,key=lambda f:counts.get(f['properties']['LocationID'],0),reverse=True):
  p=f['properties'];n=counts.get(p['LocationID'],0);writer.writerow([p['LocationID'],p['zone'],p['borough'],n,n/data['city']])
print('Created zone heatmap PNG, SVG, PDF and supporting counts in',out)
