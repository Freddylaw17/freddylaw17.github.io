import duckdb,os
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
c.execute("""copy (select id,names.primary as name,taxonomy.primary as cat,basic_category,confidence,websites,addresses,
 st_x(geometry) lo,st_y(geometry) la,operating_status,[s.dataset for s in sources] ds from read_parquet('s3://overturemaps-us-west-2/release/2026-12-16.0/theme=places/type=place/*',hive_partitioning=1)
 where bbox.xmin between -70.95 and -70.38 and bbox.ymin between -33.72 and -33.22
 and (taxonomy.primary in ('church_cathedral','christian_place_of_worship','place_of_worship','religious_organization','anglican_church','baptist_church','catholic_church','episcopal_church','evangelical_church','pentecostal_church','methodist_church','presbyterian_church','lutheran_church','orthodox_church','seventh_day_adventist_church','jehovahs_witness_kingdom_hall','mission','convents_and_monasteries','buddhist_temple','mosque','synagogue','hindu_temple','religious_destination','chapel') or basic_category in ('place_of_worship','religious_organization','church')))
 to '/tmp/sc/raw/ov.parquet' (format parquet)""")
print(c.execute("select cat,count(*) from '/tmp/sc/raw/ov.parquet' group by 1 order by 2 desc").fetchall())
