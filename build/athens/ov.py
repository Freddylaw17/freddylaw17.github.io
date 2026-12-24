import duckdb,os,sys
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';set geometry_always_xy=true;")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
BB="bbox.xmin between 22.95 and 24.15 and bbox.ymin between 37.60 and 38.40"
what=sys.argv[1]
if what=='places':
    c.execute(f"""copy (select id,names.primary as name,names.common as names,taxonomy.primary as cat,basic_category,confidence,websites,addresses,
 st_x(geometry) lo,st_y(geometry) la,operating_status,[s.dataset for s in sources] ds from read_parquet('{R}theme=places/type=place/*',hive_partitioning=1)
 where {BB} and (taxonomy.primary in ('church_cathedral','christian_place_of_worship','place_of_worship','religious_organization','anglican_church','baptist_church','catholic_church','episcopal_church','evangelical_church','pentecostal_church','methodist_church','presbyterian_church','lutheran_church','orthodox_church','seventh_day_adventist_church','jehovahs_witness_kingdom_hall','mission','convents_and_monasteries','religious_destination','chapel') or basic_category in ('place_of_worship','religious_organization','church')))
 to '/tmp/at/raw/ov.parquet' (format parquet)""")
    print(c.execute("select cat,count(*) from '/tmp/at/raw/ov.parquet' group by 1 order by 2 desc").fetchall())
elif what=='bld':
    c.execute(f"""copy (select st_x(st_centroid(geometry)) lo,st_y(st_centroid(geometry)) la,st_area_spheroid(geometry) ar,num_floors,height,subtype,class from read_parquet('{R}theme=buildings/type=building/*',hive_partitioning=1) where {BB}) to '/tmp/at/raw/ov_bld.parquet' (format parquet)""")
    print(c.execute("select count(*) from '/tmp/at/raw/ov_bld.parquet'").fetchall())
elif what=='seg':
    c.execute(f"""copy (select class,st_astext(geometry) g from read_parquet('{R}theme=transportation/type=segment/*',hive_partitioning=1) where {BB} and subtype='road' and class not in ('motorway')) to '/tmp/at/raw/ov_seg.parquet' (format parquet)""")
    print(c.execute("select class,count(*) from '/tmp/at/raw/ov_seg.parquet' group by 1").fetchall())
