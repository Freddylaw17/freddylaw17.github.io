import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
c.execute("""copy (select id,class,names.primary name,st_astext(geometry) wkt from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment/*',hive_partitioning=1)
 where subtype='rail' and bbox.xmin between 95.95 and 96.4 and bbox.ymin between 16.65 and 17.15) to '/tmp/ygn/raw/rail.parquet' (format parquet)""")
print(c.execute("select class,count(*) from '/tmp/ygn/raw/rail.parquet' group by 1").fetchall())
c.execute("""copy (select id,names.primary name,taxonomy.primary cat,st_x(geometry) lo,st_y(geometry) la,confidence from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=places/type=place/*',hive_partitioning=1)
 where bbox.xmin between 95.95 and 96.4 and bbox.ymin between 16.65 and 17.15 and (taxonomy.primary in ('train_station','railway_station') or basic_category in ('train_station','railway_station'))) to '/tmp/ygn/raw/stations.parquet' (format parquet)""")
print(c.execute("select count(*) from '/tmp/ygn/raw/stations.parquet'").fetchall(), c.execute("select name from '/tmp/ygn/raw/stations.parquet' limit 25").fetchall())
