import duckdb,os,time
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set geometry_always_xy=true;")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
t=time.time()
c.execute(f"""copy (select st_x(st_centroid(geometry)) lo,st_y(st_centroid(geometry)) la,st_area_spheroid(geometry) ar,num_floors,height,subtype,class
 from read_parquet('{R}theme=buildings/type=building/*',hive_partitioning=1)
 where bbox.xmin between 25.78 and 26.47 and bbox.ymin between 44.22 and 44.80) to '/tmp/bu/raw/ov_bld.parquet' (format parquet)""")
print('bld',c.execute("select count(*),sum(case when num_floors is not null then 1 else 0 end) from '/tmp/bu/raw/ov_bld.parquet'").fetchall(),time.time()-t,flush=True)
c.execute(f"""copy (select id,subtype,class,st_astext(geometry) g,len(connectors) nc
 from read_parquet('{R}theme=transportation/type=segment/*',hive_partitioning=1)
 where bbox.xmin between 25.78 and 26.47 and bbox.ymin between 44.22 and 44.80 and subtype='road'
 and class not in ('motorway','trunk')) to '/tmp/bu/raw/ov_seg.parquet' (format parquet)""")
print('seg',c.execute("select class,count(*) from '/tmp/bu/raw/ov_seg.parquet' group by 1 order by 2 desc").fetchall(),time.time()-t)
