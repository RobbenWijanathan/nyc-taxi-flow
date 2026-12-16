from pathlib import Path
import sys,json,math
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'.build/deps'))
import duckdb
c=duckdb.connect();c.execute("SET threads=4")
p=(root/'dataset/yellow_tripdata_2026/*.parquet').as_posix().replace("'","''")
l=(root/'dataset/taxi_zone_lookup.csv').as_posix().replace("'","''")
c.execute(f"CREATE TEMP TABLE geo_counts AS SELECT PULocationID::INT AS zone_id,isodow(tpep_pickup_datetime)>5 AS weekend,count(*) AS pickups FROM read_parquet('{p}') WHERE tpep_pickup_datetime>=TIMESTAMP '2026-08-01' AND tpep_pickup_datetime<TIMESTAMP '2026-11-01' GROUP BY 1,2")
def rows(q):
 r=c.execute(q);names=[x[0] for x in r.description];return [dict(zip(names,x)) for x in r.fetchall()]
z=rows('SELECT zone_id,sum(pickups)::BIGINT AS pickups FROM geo_counts GROUP BY 1 ORDER BY 1')
b=rows(f"SELECT Borough AS borough,sum(pickups)::BIGINT AS pickups,sum(CASE WHEN weekend THEN pickups ELSE 0 END)::BIGINT AS weekend_pickups,sum(CASE WHEN NOT weekend THEN pickups ELSE 0 END)::BIGINT AS weekday_pickups FROM geo_counts LEFT JOIN read_csv_auto('{l}') ON zone_id=LocationID WHERE Borough IN ('Manhattan','Queens','Brooklyn','Bronx','Staten Island') GROUP BY 1 ORDER BY pickups DESC")
for x in b:
 x['weekday_mean']=x['weekday_pickups']/65;x['weekend_mean']=x['weekend_pickups']/27;x['change']=(x['weekend_mean']/x['weekday_mean']-1);x['share']=x['pickups']/sum(t['pickups'] for t in b)
total=sum(x['pickups'] for x in z);city=sum(x['pickups'] for x in b)
assert total==11578807 and total-city==20279
g=json.loads((root/'dataset/taxi_zones.geojson').read_text());pts=[];rings=0
for f in g['features']:
 if f['properties']['borough'] not in [x['borough'] for x in b]:continue
 polygons=f['geometry']['coordinates'] if f['geometry']['type']=='MultiPolygon' else [f['geometry']['coordinates']]
 for poly in polygons:
  for ring in poly:pts.extend(ring);rings+=1
r={'zones':z,'boroughs':b,'total':total,'city':city,'excluded':total-city,'mapped_share':city/total,'bounds':[min(x[0] for x in pts),max(x[0] for x in pts),min(x[1] for x in pts),max(x[1] for x in pts)],'vertices':len(pts),'rings':rings}
(root/'.build/geo-aggregates.json').write_text(json.dumps(r,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in r.items() if k!='zones'},indent=2))
