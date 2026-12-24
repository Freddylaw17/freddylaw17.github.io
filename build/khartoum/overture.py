# Overture Maps places release 2026-12-16 (anonymous S3), Khartoum State bbox, all religious categories.
import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set geometry_always_xy=true;")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
c.execute(f"""copy (select id,names.primary as name,names.common as names,taxonomy.primary as cat,basic_category,confidence,websites,addresses,
 st_x(geometry) lo,st_y(geometry) la,operating_status,[s.dataset for s in sources] ds from read_parquet('{R}theme=places/type=place/*',hive_partitioning=1)
 where bbox.xmin between 31.5 and 34.4 and bbox.ymin between 14.9 and 16.7
 and (taxonomy.primary ilike '%church%' or taxonomy.primary ilike '%worship%' or taxonomy.primary ilike '%religio%' or basic_category ilike '%church%' or basic_category ilike '%worship%' or taxonomy.primary ilike '%chapel%' or taxonomy.primary in ('monastery','convent','cathedral','mission','convents_and_monasteries') or names.primary ilike '%church%' or names.primary like '%كنيس%' or names.primary ilike '%cathedral%'))
 to '/tmp/khr/raw/ov.parquet' (format parquet)""")
print(c.execute("select cat,count(*) from '/tmp/khr/raw/ov.parquet' group by 1 order by 2 desc").fetchall())
