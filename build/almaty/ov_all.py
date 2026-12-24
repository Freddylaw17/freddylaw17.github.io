# Overture Maps (release 2026-12-16.0) for the Almaty box: places of worship, buildings, road segments, addresses, division areas
import duckdb,os,time
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set geometry_always_xy=true;")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
BB="bbox.xmin between 76.62 and 77.28 and bbox.ymin between 43.00 and 43.48"
O='/tmp/al/raw/';t=time.time()
c.execute(f"""copy (select id,names.primary as name,names.common as names,taxonomy.primary as cat,basic_category,confidence,websites,addresses,
 st_x(geometry) lo,st_y(geometry) la,operating_status,[s.dataset for s in sources] ds from read_parquet('{R}theme=places/type=place/*',hive_partitioning=1)
 where {BB} and (taxonomy.primary ilike '%church%' or taxonomy.primary ilike '%worship%' or taxonomy.primary ilike '%religio%' or basic_category ilike '%church%' or basic_category ilike '%worship%' or taxonomy.primary ilike '%chapel%' or taxonomy.primary in ('monastery','convent','cathedral','mission','convents_and_monasteries')))
 to '{O}ov.parquet' (format parquet)""")
print('places',c.execute(f"select cat,count(*) from '{O}ov.parquet' group by 1 order by 2 desc").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select id,subtype,class,names.primary n,admin_level,st_astext(geometry) g from read_parquet('{R}theme=divisions/type=division_area/*',hive_partitioning=1) where {BB} and country='KZ') to '{O}ov_div.parquet' (format parquet)""")
print('div',c.execute(f"select subtype,count(*) from '{O}ov_div.parquet' group by 1").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select st_x(st_centroid(geometry)) lo,st_y(st_centroid(geometry)) la,st_area_spheroid(geometry) ar,num_floors,height,subtype,class
 from read_parquet('{R}theme=buildings/type=building/*',hive_partitioning=1) where {BB}) to '{O}ov_bld.parquet' (format parquet)""")
print('bld',c.execute(f"select count(*) from '{O}ov_bld.parquet'").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select id,subtype,class,st_astext(geometry) g,names.primary n
 from read_parquet('{R}theme=transportation/type=segment/*',hive_partitioning=1)
 where {BB} and subtype in ('road','rail')) to '{O}ov_seg.parquet' (format parquet)""")
print('seg',c.execute(f"select subtype,class,count(*) from '{O}ov_seg.parquet' group by 1,2 order by 3 desc").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select street,number,postal_city,postcode,st_x(geometry) lo,st_y(geometry) la
 from read_parquet('{R}theme=addresses/type=address/*',hive_partitioning=1) where country='KZ' and {BB}) to '{O}ov_addr.parquet' (format parquet)""")
print('addr',c.execute(f"select count(*) from '{O}ov_addr.parquet'").fetchall(),time.time()-t,flush=True)
