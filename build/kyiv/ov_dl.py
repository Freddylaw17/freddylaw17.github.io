import duckdb,os,sys
for k in list(os.environ):
    if k.startswith('AWS_'): del os.environ[k]
c=duckdb.connect();c.execute("install httpfs;load httpfs;install spatial;load spatial;set s3_region='us-west-2';")
c.execute("create secret (type s3, provider config, key_id '', secret '', region 'us-west-2')")
R='s3://overturemaps-us-west-2/release/2026-12-16.0/'
B="bbox.xmin between 30.22 and 30.85 and bbox.ymin between 50.20 and 50.60"
what=sys.argv[1]
if what=='places':
    c.execute(f"""copy (select id,names.primary as name,names.common as names,taxonomy.primary as cat,taxonomy.alternates alts,basic_category,confidence,websites,socials,addresses,
 st_x(geometry) lo,st_y(geometry) la,operating_status,[s.dataset for s in sources] ds from read_parquet('{R}theme=places/type=place/*',hive_partitioning=1)
 where {B} and (taxonomy.primary ilike '%church%' or taxonomy.primary in ('christian_place_of_worship','place_of_worship','religious_organization','mission','convents_and_monasteries','religious_destination','chapel','monastery','mosque','synagogue','buddhist_temple','hindu_temple','kingdom_hall','jehovahs_witness_kingdom_hall') or basic_category in ('place_of_worship','religious_organization','church')))
 to '/tmp/ky/raw/ov.parquet' (format parquet)""")
    print(c.execute("select cat,count(*) from '/tmp/ky/raw/ov.parquet' group by 1 order by 2 desc").fetchall())
if what=='seg':
    c.execute(f"""copy (select class,st_astext(geometry) g from read_parquet('{R}theme=transportation/type=segment/*',hive_partitioning=1)
 where {B} and subtype='road' and class not in ('motorway','motorway_link')) to '/tmp/ky/raw/ov_seg.parquet' (format parquet)""")
    print(c.execute("select class,count(*) from '/tmp/ky/raw/ov_seg.parquet' group by 1 order by 2 desc").fetchall())
if what=='bld':
    c.execute(f"""copy (select st_x(st_centroid(geometry)) lo,st_y(st_centroid(geometry)) la,st_area_spheroid(st_flipcoordinates(geometry)) ar,height,num_floors,class,subtype from read_parquet('{R}theme=buildings/type=building/*',hive_partitioning=1)
 where {B}) to '/tmp/ky/raw/ov_bld.parquet' (format parquet)""")
    print(c.execute("select subtype,count(*) from '/tmp/ky/raw/ov_bld.parquet' group by 1 order by 2 desc").fetchall())
