import sys, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent/'deps'))
import duckdb
root=Path(__file__).resolve().parent.parent
con=duckdb.connect()
con.execute("SET threads=4")
con.execute("SET memory_limit='2GB'")
src=(root/'dataset/yellow_tripdata_2026/*.parquet').as_posix().replace("'","''")
lookup=(root/'dataset/taxi_zone_lookup.csv').as_posix().replace("'","''")
print(con.execute(f"DESCRIBE SELECT * FROM read_parquet('{src}')").fetchall(),flush=True)
con.execute(f"""CREATE TEMP VIEW raw AS SELECT *,
  (epoch(timezone('America/New_York', tpep_dropoff_datetime::TIMESTAMP))-epoch(timezone('America/New_York',tpep_pickup_datetime::TIMESTAMP)))/60.0 AS duration,
  tpep_pickup_datetime::TIMESTAMP AS pickup_at,
  tpep_dropoff_datetime::TIMESTAMP AS dropoff_at
  FROM read_parquet('{src}')""")
con.execute("""CREATE TEMP TABLE pickups AS SELECT pickup_at, PULocationID::INT AS zone_id, trip_distance, duration, total_amount,
 CASE WHEN dropoff_at IS NULL OR (dropoff_at::DATE=DATE '2026-11-01' AND hour(dropoff_at)=1) THEN FALSE
 WHEN NOT coalesce(duration BETWEEN 1 AND 180,FALSE) THEN FALSE
 WHEN NOT coalesce(trip_distance BETWEEN .05 AND 100 AND NOT isnan(trip_distance),FALSE) THEN FALSE
 WHEN trip_distance*60/duration>80 THEN FALSE
 WHEN NOT coalesce(fare_amount BETWEEN .01 AND 500 AND total_amount BETWEEN .01 AND 1000 AND NOT isnan(fare_amount) AND NOT isnan(total_amount),FALSE) THEN FALSE
 ELSE TRUE END AS accepted
 FROM raw WHERE pickup_at >= TIMESTAMP '2026-08-01' AND pickup_at < TIMESTAMP '2026-11-01'""")
def rows(q):
 c=con.execute(q); names=[x[0] for x in c.description];return [dict(zip(names,r)) for r in c.fetchall()]
data={}
data['counts']=rows('SELECT count(*) AS pickups, count(*) FILTER(WHERE accepted) AS accepted FROM pickups')[0]
assert data['counts']=={'pickups':11578807,'accepted':10881476},data['counts']
data['monthly']=rows("SELECT strftime(pickup_at,'%Y-%m') AS month,count(*) AS pickups,count(*)/count(DISTINCT pickup_at::DATE)::DOUBLE AS mean_daily FROM pickups GROUP BY 1 ORDER BY 1")
data['daily']=rows("SELECT strftime(pickup_at,'%Y-%m-%d') AS date,count(*) AS pickups FROM pickups GROUP BY 1 ORDER BY 1")
data['heat']=rows("SELECT isodow(pickup_at)-1 AS weekday,hour(pickup_at) AS hour,count(*) AS pickups,count(*)/count(DISTINCT pickup_at::DATE)::DOUBLE AS mean_pickups FROM pickups GROUP BY 1,2 ORDER BY 1,2")
data['hotspots']=rows(f"SELECT zone_id,coalesce(Zone,'Unknown') AS zone,count(*) AS pickups,count(*)/11578807.0 AS share FROM pickups LEFT JOIN read_csv_auto('{lookup}') ON zone_id=LocationID WHERE zone_id BETWEEN 1 AND 263 GROUP BY 1,2 ORDER BY pickups DESC,zone_id LIMIT 8")
data['airport']=rows("SELECT CASE zone_id WHEN 132 THEN 'JFK' WHEN 138 THEN 'LaGuardia' ELSE 'Other zones' END AS category,count(*) AS trips,quantile_disc(trip_distance,.5) AS exact_median_miles,quantile_disc(total_amount,.5) AS exact_median_charge FROM pickups WHERE accepted GROUP BY 1 ORDER BY 1")
data['airport_project_medians']=[{'category':'JFK','median_miles':17.0,'median_charge':88.46},{'category':'LaGuardia','median_miles':9.4,'median_charge':70.76},{'category':'Other zones','median_miles':1.9,'median_charge':23.72}]
data['distance']=rows("SELECT CASE WHEN trip_distance<1 THEN '1: <1 mile' WHEN trip_distance<3 THEN '2: 1–<3 miles' WHEN trip_distance<10 THEN '3: 3–<10 miles' ELSE '4: 10+ miles' END AS band,count(*) AS trips,sum(total_amount) AS charges,count(*)/10881476.0 AS trip_share,sum(total_amount)/sum(sum(total_amount)) OVER() AS charge_share FROM pickups WHERE accepted GROUP BY 1 ORDER BY 1")
data['duration']=rows("SELECT isodow(pickup_at)>5 AS weekend,hour(pickup_at) AS hour,count(*) AS trips,quantile_disc(duration,.25) AS q25,quantile_disc(duration,.5) AS median,quantile_disc(duration,.75) AS q75 FROM pickups WHERE accepted AND trip_distance BETWEEN 2 AND 3 GROUP BY 1,2 ORDER BY 1,2")
(root/'.build/aggregates.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k not in ['heat','daily','duration']},indent=2),flush=True)
print('PEAK',max(data['heat'],key=lambda r:r['mean_pickups']))
print('DURATION EXTREMES', min([x for x in data['duration'] if not x['weekend']],key=lambda r:r['median']),max([x for x in data['duration'] if not x['weekend']],key=lambda r:r['median']))
