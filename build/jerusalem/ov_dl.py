# Overture Maps places (release 2026-12-16) in the Jerusalem box, places of worship and religious organisations.
import duckdb
c=duckdb.connect();c.execute("install httpfs;load httpfs;");c.execute("create secret anon (type s3, key_id '', secret '', region 'us-west-2')")
rel=__import__('sys').argv[1] if len(__import__('sys').argv)>1 else '2026-12-16.0'
q=f"""copy (select id,names.primary as name,taxonomy.primary as cat,basic_category,confidence,websites,addresses,operating_status,
 st_y(geometry) lat,st_x(geometry) lon, names.rules as allnames
 from read_parquet('s3://overturemaps-us-west-2/release/{rel}/theme=places/type=place/*',hive_partitioning=1)
 where bbox.xmin between 35.08 and 35.33 and bbox.ymin between 31.70 and 31.90
 and (basic_category in ('christian_place_of_worship','religious_organization','place_of_worship') or taxonomy.primary ilike '%worship%' or taxonomy.primary ilike '%church%' or names.primary ilike '%church%' or names.primary ilike '%כנסי%' or names.primary ilike '%كنيس%' or names.primary ilike '%congregation%' or names.primary ilike '%קהיל%'))
 to '/tmp/jlm/raw/ov_jlm.parquet' (format parquet)"""
c.execute("install spatial;load spatial;")
c.execute(q)
print(c.execute("select count(*),count(distinct cat) from '/tmp/jlm/raw/ov_jlm.parquet'").fetchall())
