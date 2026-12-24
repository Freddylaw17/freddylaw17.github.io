# Overture buildings 2026-12-16 (mostly OpenStreetMap) in the Yangon box: church buildings and any building whose name looks like a church.
import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
c.execute("""copy (select id,names.primary as name,names.common as common,class,subtype,[s.dataset for s in sources] ds,[s.record_id for s in sources] rid,
 st_x(st_centroid(geometry)) lo,st_y(st_centroid(geometry)) la,st_area(geometry)*111320*106500 m2 from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building/*',hive_partitioning=1)
 where bbox.xmin between 95.95 and 96.4 and bbox.ymin between 16.65 and 17.15
 and (class in ('church','cathedral','chapel','religious') or subtype='religious' or regexp_matches(lower(coalesce(names.primary,'')),'church|cathedral|chapel|ခရစ်|ဘုရားကျောင်း|အသင်းတော်|baptist|methodist|catholic|anglican|adventist')))
 to '/tmp/ygn/raw/ovb.parquet' (format parquet)""")
print(c.execute("select class,subtype,count(*),count(name) from '/tmp/ygn/raw/ovb.parquet' group by 1,2 order by 3 desc").fetchall())
