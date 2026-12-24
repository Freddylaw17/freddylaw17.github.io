import duckdb,os,time
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set geometry_always_xy=true;")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
t=time.time()
c.execute(f"""copy (select street,number,postal_city,address_levels,st_x(geometry) lo,st_y(geometry) la
 from read_parquet('{R}theme=addresses/type=address/*',hive_partitioning=1)
 where country='RO' and bbox.xmin between 25.78 and 26.47 and bbox.ymin between 44.22 and 44.80) to '/tmp/bu/raw/ov_addr.parquet' (format parquet)""")
print(c.execute("select count(*) from '/tmp/bu/raw/ov_addr.parquet'").fetchall(),time.time()-t)
c.execute(f"""copy (select names.primary n,st_astext(geometry) g from read_parquet('{R}theme=transportation/type=segment/*',hive_partitioning=1)
 where bbox.xmin between 25.78 and 26.47 and bbox.ymin between 44.22 and 44.80 and subtype='road' and names.primary is not null) to '/tmp/bu/raw/ov_streets.parquet' (format parquet)""")
print(c.execute("select count(*) from '/tmp/bu/raw/ov_streets.parquet'").fetchall(),time.time()-t)
