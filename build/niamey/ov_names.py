# Overture places 2026-12-16, Niamey box, any category: names that look like churches or parishes (second, wider pass).
import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
c.execute("""copy (select id,names.primary as name,taxonomy.primary as cat,confidence,websites,st_x(geometry) lo,st_y(geometry) la from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=places/type=place/*',hive_partitioning=1)
 where bbox.xmin between 1.85 and 2.40 and bbox.ymin between 13.30 and 13.75
 and regexp_matches(lower(names.primary),'[ée]glise|eglise|church|paroisse|chapel|cath[ée]dral|temple|assembl[ée]e|evang|[ée]vang|baptist|adventist|catholi|saint|sainte|mission|pentec|minist|aumon')) to 'raw/ov2.parquet' (format parquet)""")
for r in c.execute("select name,cat,round(la,5),round(lo,5),round(confidence,2) from 'raw/ov2.parquet' order by name").fetchall(): print(r)
