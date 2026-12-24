# Overture Maps places 2026-12-16 in the Karachi box: places of worship and religious organisations.
import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
c.execute("""copy (select id,names.primary as name,taxonomy.primary as cat,basic_category,confidence,websites,addresses,
 st_x(geometry) lo,st_y(geometry) la,operating_status,[s.dataset for s in sources] ds from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=places/type=place/*',hive_partitioning=1)
 where bbox.xmin between -7.85 and -7.30 and bbox.ymin between 33.40 and 33.75
 and (taxonomy.primary in ('church_cathedral','christian_place_of_worship','place_of_worship','religious_organization','anglican_church','baptist_church','catholic_church','episcopal_church','evangelical_church','pentecostal_church','methodist_church','presbyterian_church','lutheran_church','orthodox_church','seventh_day_adventist_church','jehovahs_witness_kingdom_hall','mission','convents_and_monasteries','religious_destination','chapel','religious_school')
  or basic_category in ('place_of_worship','religious_organization','church','christian_place_of_worship')
  or regexp_matches(lower(names.primary),'church|cathedral|chapel|کلیسا|[ée]glise|كنيسة|chapelle|basilique')))
 to '/tmp/cas/raw/ov.parquet' (format parquet)""")
print(c.execute("select cat,count(*) from '/tmp/cas/raw/ov.parquet' group by 1 order by 2 desc limit 30").fetchall())
