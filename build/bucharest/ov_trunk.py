# trunk roads (national roads through villages, usually with pavements) added to the walking network; motorways stay out
import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set geometry_always_xy=true;")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
c.execute(f"""copy (select id,subtype,class,st_astext(geometry) g,len(connectors) nc
 from read_parquet('{R}theme=transportation/type=segment/*',hive_partitioning=1)
 where bbox.xmin between 25.78 and 26.47 and bbox.ymin between 44.22 and 44.80 and subtype='road' and class='trunk') to '/tmp/bu/raw/ov_trunk.parquet' (format parquet)""")
print(c.execute("select count(*) from '/tmp/bu/raw/ov_trunk.parquet'").fetchall())
