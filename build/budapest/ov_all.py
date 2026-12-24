import duckdb,os,time
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set geometry_always_xy=true;")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
BB="bbox.xmin between 18.90 and 19.36 and bbox.ymin between 47.30 and 47.65"
t=time.time()
c.execute(f"""copy (select id,names.primary as name,taxonomy.primary as cat,basic_category,confidence,websites,addresses,
 st_x(geometry) lo,st_y(geometry) la,operating_status,[s.dataset for s in sources] ds from read_parquet('{R}theme=places/type=place/*',hive_partitioning=1)
 where {BB} and (taxonomy.primary ilike '%church%' or taxonomy.primary ilike '%worship%' or taxonomy.primary ilike '%religio%' or basic_category ilike '%church%' or basic_category ilike '%worship%' or taxonomy.primary ilike '%chapel%' or taxonomy.primary in ('monastery','convent','cathedral')))
 to '/tmp/bp/raw/ov.parquet' (format parquet)""")
print('places',c.execute("select cat,count(*) from '/tmp/bp/raw/ov.parquet' group by 1 order by 2 desc").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select st_x(st_centroid(geometry)) lo,st_y(st_centroid(geometry)) la,st_area_spheroid(geometry) ar,num_floors,height,subtype,class
 from read_parquet('{R}theme=buildings/type=building/*',hive_partitioning=1) where {BB}) to '/tmp/bp/raw/ov_bld.parquet' (format parquet)""")
print('bld',c.execute("select count(*) from '/tmp/bp/raw/ov_bld.parquet'").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select id,subtype,class,st_astext(geometry) g,names.primary n
 from read_parquet('{R}theme=transportation/type=segment/*',hive_partitioning=1)
 where {BB} and subtype='road' and class not in ('motorway')) to '/tmp/bp/raw/ov_seg.parquet' (format parquet)""")
print('seg',c.execute("select class,count(*) from '/tmp/bp/raw/ov_seg.parquet' group by 1 order by 2 desc").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select street,number,postal_city,postcode,st_x(geometry) lo,st_y(geometry) la
 from read_parquet('{R}theme=addresses/type=address/*',hive_partitioning=1) where country='HU' and {BB}) to '/tmp/bp/raw/ov_addr.parquet' (format parquet)""")
print('addr',c.execute("select count(*) from '/tmp/bp/raw/ov_addr.parquet'").fetchall(),time.time()-t,flush=True)
