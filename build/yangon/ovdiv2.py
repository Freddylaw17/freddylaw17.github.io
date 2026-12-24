import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
c.execute("""copy (select a.id,a.subtype,a.names.primary as name,d.names.common['en'] en,d.names.common['my'] my, d.sources[1].record_id rid, st_astext(a.geometry) wkt from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division_area/*',hive_partitioning=1) a
 left join read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=divisions/type=division/*',hive_partitioning=1) d on a.division_id=d.id
 where a.bbox.xmin between 95.9 and 96.45 and a.bbox.ymin between 16.6 and 17.2 and d.bbox.xmin between 95.8 and 96.5 and d.bbox.ymin between 16.5 and 17.3) to '/tmp/ygn/raw/ovdiv2.parquet' (format parquet)""")
print(c.execute("select subtype,count(*),count(en) from '/tmp/ygn/raw/ovdiv2.parquet' group by 1").fetchall())
print(c.execute("select name,en,rid from '/tmp/ygn/raw/ovdiv2.parquet' where subtype='microhood' limit 30").fetchall())
