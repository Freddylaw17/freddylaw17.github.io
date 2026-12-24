# Build scripts of each map

Copied 24 Dec 2026 from the folders each map was built in. They are the record of how every figure on a map was made.
They read downloads kept in temporary folders (`/tmp/<city>/raw/` and `/tmp/<city>/work/`) that were not kept, so they do not run as they stand: fetch the inputs below again first. The walking-access measure and the Gap Index can be rebuilt from open, pinned inputs with `tools/rebuild/` (README "Rebuilding the figures").

Inputs are listed as the scripts name them (raw files) and the web addresses written in the scripts; the map's own method notes and Sources list name each dataset in full.

## accra

- raw files: `census2021.json`, `gha.osm.pbf`, `ov.parquet`
- addresses in the scripts: https://statsbank.statsghana.gov.gh/api/v2/tables/

## addis-ababa

- raw files: none named

## algiers

- raw files: `ov.parquet`, `rwi.csv`, `wp2020.tif`, `wp2025.tif`
- addresses in the scripts: http://localhost:8765/algiers/, https://eglise-catholique-algerie.org/, https://eglise-catholique-algerie.org/eglise-algerie/diocese-alger/, https://en.wikipedia.org/wiki/, https://fr.wikipedia.org/wiki/, https://gcatholic.org/churches/local/algi0-n, https://ics-uk.org/algeria/algiers, https://www.openstreetmap.org/way/433111528, https://www.openstreetmap.org/way/527276118, https://www.openstreetmap.org/way/53228682, https://www.openstreetmap.org/way/591578558

## almaty

- raw files: `rm_objects.json`
- addresses in the scripts: https://religionmap.kz/ru/object/, https://www.google.com/maps/dir/?api=1&destination=

## amsterdam

- raw files: `ams.osm.pbf`, `g_wijken.json`, `kt0.json`, `vk_2019_vol.gpkg`, `vk_2024.gpkg`
- addresses in the scripts: http://localhost:8765/, http://tituskapel.nl/, http://wesleymethodistamsterdam.org/, http://www.actsrevival.org/, http://www.amstelgemeente.nl/, http://www.armeensekerk.org/, http://www.assembleiadedeusamsterdam.org/, http://www.ebg.nl/, http://www.friendsinchristministries.nl/, http://www.gkin.org/, http://www.gloriouschapel.org/, http://www.gokn.org/

## athens

- raw files: `adm_geom.json`, `ov.parquet`, `ov_bld.parquet`, `ov_seg.parquet`
- addresses in the scripts: https://www.google.com/maps/dir/?api=1&destination=

## auckland

- raw files: `akl_bbbike.pbf`, `charities_akl_rel.json`
- addresses in the scripts: http://www.daghewardmills.org/

## baghdad

- raw files: `ov.parquet`
- addresses in the scripts: https://api-prod.raw-data.hotosm.org/v1/snapshot/, https://api-prod.raw-data.hotosm.org/v1/tasks/status/

## bangkok

- raw files: `ov_bkk.parquet`
- addresses in the scripts: http://localhost:8765/

## bogota

- raw files: `ov.parquet`
- addresses in the scripts: https://serviciosgis.catastrobogota.gov.co/arcgis/rest/services/catastro/placadomiciliaria/MapServer/0/query

## brussels

- raw files: `bru.pbf`

## bucharest

- raw files: `arb_geo.json`, `arb_parishes_raw.json`, `cimec_geo.json`, `cimec_rows.json`, `nominatim_cache.json`, `ov.parquet`, `ov_addr.parquet`, `ov_bld.parquet`, `ov_seg.parquet`, `ov_streets.parquet`, `ov_trunk.parquet`
- addresses in the scripts: https://nominatim.openstreetmap.org/search?format=json&limit=1&addressdetails=1&countrycodes=ro&q=, https://www.google.com/maps/dir/?api=1&destination=

## budapest

- raw files: `ov.parquet`, `ov_addr.parquet`, `ov_bld.parquet`, `ov_seg.parquet`
- addresses in the scripts: https://www.google.com/maps/dir/?api=1&destination=

## buenos-aires

- raw files: `ba_city.osm.pbf`, `ba_prov.osm.pbf`, `canc_all.json`, `gcatholic.json`, `ov.parquet`
- addresses in the scripts: https://gcatholic.org, https://www.cancilleria.gob.ar/es/ministerio-de-relaciones-exteriores-comercio-internacional-y-culto/secretaria-de-culto/listado-de-iglesias?page=%d

## cairo

- raw files: none named

## caracas

- raw files: `gcatholic.json`, `ov.parquet`
- addresses in the scripts: https://gcatholic.org

## casablanca

- raw files: `cp.json`, `ov.parquet`, `rwi.csv`, `wp2020.tif`, `wp2025.tif`
- addresses in the scripts: http://localhost:8765/casablanca/, https://casablancachurch.org, https://dioceserabat.org/accueil-2/les-paroisses/, https://en.wikipedia.org/wiki/Evangelical_Church_in_Morocco, https://en.wikipedia.org/wiki/Protestantism_in_Morocco, https://europe.anglican.org/news/latest-news/st-johns-casablanca-grand-opening-new-community-centre, https://fr.wikipedia.org/wiki/%C3%89glise_Notre-Dame-de-Lourdes_de_Casablanca, https://gcatholic.org/churches/africa/, https://grforafrica.blogspot.com/2019/03/historic-inauguration-of-church-in.html, https://lepetitjournal.com/casablanca/communaute/culte-chretien-les-lieux-de-rendez-vous-casablanca-72946, https://mospat.ru/en/news/93995, https://orthodoxtimes.com/?p=4029

## copenhagen

- raw files: `cph.osm.pbf`, `tsreg.json`
- addresses in the scripts: https://api.statbank.dk/v1/data, https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=dk&q=, https://www.google.com/maps/dir/?api=1&destination=

## dar-es-salaam

- raw files: `coastal.osm.pbf`, `cp_wards.json`, `dar.osm.pbf`, `gcatholic.json`, `nbo.osm.pbf`, `ov.parquet`
- addresses in the scripts: http://localhost:8765/, http://localhost:8765/nairobi/sw/

## dhaka

- raw files: none named

## doha

- raw files: `qatar.osm.pbf`
- addresses in the scripts: http://www.rosarychurchqatar.com, https://en.wikipedia.org/wiki/, https://www.anglicanchurchinqatar.org/, https://www.anglicanchurchinqatar.org/anglican-centre, https://www.dohaguides.com/churches-in-qatar-religious-complex/, https://www.dohaguides.com/orthodox-churches-in-qatar/, https://www.openstreetmap.org/node/7432622986, https://www.openstreetmap.org/way/239712848, https://www.openstreetmap.org/way/239713638

## dubai

- raw files: none named
- addresses in the scripts: http://www.dubaichurch.com/, http://www.dubaichurch.com/History, https://christchurchjebelali.org/, https://en.wikipedia.org/wiki/, https://holytrinitychurchdubai.org/, https://holytrinitychurchdubai.org/guest-congregation/, https://sfacja.org/, https://www.angloinfo.com/dubai/directory/lifestyle/religion, https://www.eccdubai.org/, https://www.eccdubai.org/visit-us, https://www.google.com/maps/dir/?api=1&destination=, https://www.openstreetmap.org/node/1532272198

## dublin

- raw files: `dd_parish_urls.txt`, `dublin.pbf`, `rccg_dub.txt`
- addresses in the scripts: https://nominatim.openstreetmap.org/search?

## frankfurt

- raw files: none named
- addresses in the scripts: https://www.befg.de, https://www.befg.de/der-befg/struktur/gemeinden

## geneva

- raw files: `bld.json`, `directory.json`, `ecr_parishes.json`, `geocode_cache.json`, `lake_ident.json`, `nyon_communes.json`, `pow.json`, `rail.json`, `res_list.json`, `sirene.json`, `stations.json`
- addresses in the scripts: http://localhost:8765, http://localhost:8765/paris/, http://localhost:8765/paris/en/, https://api-adresse.data.gouv.fr/search/?, https://api3.geo.admin.ch/rest/services/api/SearchServer?, https://holytrinitygeneva.org, https://recherche-entreprises.api.gouv.fr/search?activite_principale=94.91Z&code_commune=, https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/, https://www.churchofscotlandgeneva.com, https://www.clsgeneva.org, https://www.crossroadschurch.fr, https://www.diocesedegeneve.net

## havana

- raw files: `ov.parquet`
- addresses in the scripts: http://localhost:8765, http://localhost:8765/havana/

## helsinki

- raw files: `helsinki.osm.pbf`, `ov.parquet`
- addresses in the scripts: https://stat.hel.fi/api/v1/fi/Aluesarjat/, https://www.google.com/maps/dir/?api=1&destination=

## ho-chi-minh-city

- raw files: `l6geom.json`, `ov.parquet`, `saigon.pbf`, `wp2025.tif`
- addresses in the scripts: https://gcatholic.org, https://maps.mail.ru/osm/tools/overpass/api/interpreter

## istanbul

- raw files: `marmara.osm.pbf`
- addresses in the scripts: http://localhost:8765/istanbul/, https://en.wikipedia.org/wiki/List_of_active_Armenian_churches_in_Turkey, https://eurobishop.blogspot.com/2010/04/church-of-resurrection-pera-istanbul-is.html, https://protestankiliseler.org/sehir/istanbul/, https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/, https://tr.wikipedia.org/wiki/, https://www.google.com/maps/dir/?api=1&destination=, https://www.openstreetmap.org/

## jakarta

- raw files: none named

## jerusalem

- raw files: `ov_jlm.parquet`
- addresses in the scripts: http://localhost:8765/

## johannesburg

- raw files: `cat_listings.txt`, `gauteng.osm.pbf`, `ov.parquet`, `webcheck.txt`
- addresses in the scripts: https://gksa.org.za/kerke/, https://nominatim.openstreetmap.org/search?, https://www.gksa.org.za/, https://www.gksa.org.za/kerke, https://www.gksa.org.za/kerke/

## kabul

- raw files: `wp2020.tif`, `wp2025.tif`
- addresses in the scripts: http://localhost:8765/kabul/, https://api-prod.raw-data.hotosm.org/v1/snapshot/, https://api-prod.raw-data.hotosm.org/v1/tasks/status/

## kampala

- raw files: `ov.parquet`, `uga.osm.pbf`
- addresses in the scripts: http://localhost:8765/, http://localhost:8765/nairobi/sw/

## karachi

- raw files: `ov.parquet`

## khartoum

- raw files: `osm.json`, `ov.parquet`

## kinshasa

- raw files: `grid3_cod_kinshasa_religious_centers_v1_0.gpkg`, `ov.parquet`

## kuala-lumpur

- raw files: `adm2.geojson`, `gpm.json`, `mcm.json`, `wp2020.tif`
- addresses in the scripts: https://open.dosm.gov.my/dashboard/kawasanku/%s/%s/%s, https://www

## kyiv

- raw files: `adm.json`, `ov.parquet`, `ov_bld.parquet`, `ov_seg.parquet`, `q2.json`, `tmp.tif`, `webpages.json`
- addresses in the scripts: https://adventist.ua/churches/, https://data.worldpop.org/GIS/, https://www.google.com/maps/dir/?api=1&destination=

## lagos

- raw files: none named

## lima

- raw files: `gcatholic.json`, `ov.parquet`, `tiles.txt`
- addresses in the scripts: https://gcatholic.org

## lisbon

- raw files: `bgri2021_aml.geojson`, `gcatholic.json`, `lisboa.osm.pbf`, `ov.parquet`, `setubal.osm.pbf`
- addresses in the scripts: https://gcatholic.org, https://services.arcgis.com/CCZiGSEQbAxxFVh3/arcgis/rest/services/BGRI_Censos_2021/FeatureServer/3/query

## luanda

- raw files: `gcatholic.json`, `ov.parquet`
- addresses in the scripts: http://localhost:8765/luanda/, https://gcatholic.org/churches/africa/, https://gcatholic.org/dioceses/diocese/

## luxembourg

- raw files: `addresses.csv`, `loc.csv`, `lux.osm.pbf`, `paren.json`
- addresses in the scripts: https://anglican.lu/, https://ccclux.com/, https://nak.lu/, https://protestant.lu/, https://www.adventiste.lu/, https://www.allnationschurch.com/, https://www.biserica.lu/, https://www.eblux.org/, https://www.jesus.lu/, https://www.la-rencontre.lu/, https://www.ref-lux.eu/

## madrid

- raw files: `mad.osm.pbf`
- addresses in the scripts: https://www.archimadrid.org/index.php?option=com_archimadrid&task=datos_parroquia&format=ajax&, https://www.cartociudad.es/geocoder/api/geocoder/candidates?

## manila

- raw files: `ncr.pbf`, `wp2020.tif`
- addresses in the scripts: https://gcatholic.org

## mexico-city

- raw files: none named
- addresses in the scripts: https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/, https://www.google.com/maps/dir/?api=1&destination=

## milan

- raw files: `lomb.osm.pbf`

## moscow

- raw files: `moscow.osm.pbf`, `mp_data.json`, `sda_moscow.json`
- addresses in the scripts: http://localhost:8765/moscow/, https://cathmos.ru/, https://cathmos.ru/org/moskva-prihod-svyatogo-lyudovika/, https://cathmos.ru/org/moskva-prihod-svyatoj-olgi/, https://mosadvent.ru/, https://moseparh.ru/wp-content/scripts/service.php, https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=ru&q=, https://www.google.com/maps/dir/?api=1&destination=, https://yandex.ru/maps/

## mumbai

- raw files: none named
- addresses in the scripts: http://localhost:8765/mumbai/, https://nominatim.openstreetmap.org/search?

## nairobi

- raw files: `gcatholic.json`, `nbo.osm.pbf`, `ov.parquet`
- addresses in the scripts: http://localhost:8765/, http://localhost:8765/nairobi/sw/

## niamey

- raw files: `ov.parquet`, `rwi.csv`, `wp2020.tif`, `wp2025.tif`
- addresses in the scripts: http://localhost:8765/niamey/, http://localhost:8765/niamey/fr/, https://eglisecatholiqueniger.org/, https://en.wikipedia.org/wiki/Our_Lady_of_Perpetual_Help_Cathedral, https://fr.wikipedia.org/wiki/Archidioc%C3%A8se_de_Niamey, https://gcatholic.org/churches/africa/, https://secourstiersmonde.org/projets/soutien-a-la-paroisse-de-saga/, https://www.copticsolidarity.org/2016/01/24/a-year-after-70-churches-destroyed-in-anti-charlie-niger-riots/, https://www.openstreetmap.org/

## oslo

- raw files: `brreg_enheter.json`, `brreg_underenheter.json`, `cl_delbydel.json`, `kirkesok_oslo.json`, `ks_markers.json`, `oslo.osm.pbf`, `ov.parquet`
- addresses in the scripts: http://localhost:8765, http://localhost:8765/oslo/, http://localhost:8765/oslo/no/, http://www.opengis.net/gml/3.2, http://www.opengis.net/wfs/2.0, https://data.brreg.no/enhetsregisteret/api/, https://kirkesokapi.azurewebsites.net/api/churches/id/, https://skjema.geonorge.no/SOSI/produktspesifikasjon/StatEnheterGrunnkretser/20240101, https://statistikkbanken.oslo.kommune.no/api/v2, https://ws.geonorge.no/adresser/v1/sok?kommunenummer=0301&treffPerSide=3&sok=, https://www.google.com/maps/dir/?api=1&destination=

## paris

- raw files: `paris_paroisses.json`, `sirene_9491.json`
- addresses in the scripts: http://localhost:8765/paris/, http://localhost:8765/paris/en/, https://recherche-entreprises.api.gouv.fr/search?, https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/, https://www.google.com/maps/dir/?api=1&destination=

## phnom-penh

- raw files: `osm_pow.json`, `ov.parquet`, `wp2025.tif`

## prague

- raw files: `apha_parishes.json`, `ov.parquet`, `prague.osm.pbf`, `vfr_units.json`, `wd.json`
- addresses in the scripts: https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=cz&q=, https://query.wikidata.org/sparql?query=, https://www.google.com/maps/dir/?api=1&destination=

## riyadh

- raw files: none named

## sanaa

- raw files: none named
- addresses in the scripts: http://localhost:8765/sanaa/, https://api-prod.raw-data.hotosm.org/v1/snapshot/, https://api-prod.raw-data.hotosm.org/v1/tasks/status/, https://en.wikipedia.org/wiki/Christianity_in_Oman, https://en.wikipedia.org/wiki/Church_of_Our_Lady_of_the_Rosary, https://en.wikipedia.org/wiki/Enda_Mariam_Cathedral, https://en.wikipedia.org/wiki/Our_Lady_of_the_Good_Shepherd_Cathedral, https://en.wikipedia.org/wiki/Religion_in_Eritrea, https://en.wikipedia.org/wiki/St._Francis_Xavier_Church, https://gcatholic.org/churches/africa/4819, https://gcatholic.org/churches/asia-mideast/16002, https://www.openstreetmap.org/

## santiago

- raw files: `Santiago.osm.pbf`, `arq_parishes.json`, `ov.parquet`, `zones.geojson`
- addresses in the scripts: http://localhost:8765, https://gcatholic.org/churches/local/, https://gcatholic.org/churches/parishes/

## sao-paulo

- raw files: `ov_sp.parquet`

## seoul

- raw files: `dongs_osm.geojson`, `gapck_churches.json`, `gu_osm.geojson`, `kmc_churches.csv`, `osm_adm.json`, `osm_bld.json`, `osm_hw.json`, `pop_age_dong.csv`, `survey_religion.csv`
- addresses in the scripts: https://data.seoul.go.kr/dataList/, https://datafile.seoul.go.kr/bigfile/iot/inf/nio_download.do?&useCache=false, https://gapck.org/api/churches?type=addr&q=%EC%84%9C%EC%9A%B8&nh=&page=, https://his.kmc.or.kr/address/church?search_ac=, https://map.kakao.com/link/map/, https://map.naver.com/p/search/, https://maps.mail.ru/osm/tools/overpass/api/interpreter, https://nominatim.openstreetmap.org/search?, https://overpass.kumi.systems/api/interpreter, https://stat.eseoul.go.kr/statHtml/statHtml.do?orgId=201&tblId=

## shenzhen

- raw files: none named

## singapore

- raw files: none named
- addresses in the scripts: https://directory.streamsoflife.sg/, https://nccs.org.sg/about/members/full-founder-members/, https://www.openstreetmap.org/

## stockholm

- raw files: `ov.parquet`, `stockholm.osm.pbf`
- addresses in the scripts: https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=pl&q=, https://www.google.com/maps/dir/?api=1&destination=

## sydney

- raw files: `acnc.csv`, `ais24.csv`, `erp_ts.xlsx`, `mbcounts.xlsx`, `seifa.xlsx`

## taipei

- raw files: `gc_pages.json`, `gc_rows.json`, `inc112.csv`, `mi_ntp_rows.json`, `mi_tpe_rows.json`, `ntpc_church.csv`, `osm_pow.json`, `osm_res.json`, `osm_routes.json`, `osm_st.json`, `pop10912.csv`, `pop11511.csv`, `tpe_church_fa.csv`, `tpe_relig.csv`
- addresses in the scripts: https://gcatholic.org/churches/asia-east/, https://gcatholic.org/churches/local/taip0, https://maps.mail.ru/osm/tools/overpass/api/interpreter

## tehran

- raw files: `ov.parquet`
- addresses in the scripts: https://api-prod.raw-data.hotosm.org/v1/snapshot/, https://api-prod.raw-data.hotosm.org/v1/tasks/status/, https://www.google.com/maps/dir/?api=1&destination=, https://www.wikidata.org/wiki/

## toronto

- raw files: `former.geojson`
- addresses in the scripts: http://localhost:8765/

## tunis

- raw files: `rwi.csv`, `wp2020.tif`, `wp2025.tif`
- addresses in the scripts: http://localhost:8765/tunis/, https://en.wikipedia.org/wiki/, https://fr.wikipedia.org/wiki/, https://www.eglisecatholiquetunisie.com/, https://www.eglisecatholiquetunisie.com/les-paroisses/, https://www.openstreetmap.org/, https://www.webdo.tn/fr/actualite/chroniques/diversite-tunisienne-les-orthodoxes-fetent-paques-ce-dimanche/204872/, https://www.webdo.tn/fr/actualite/chroniques/lintrouvable-premiere-eglise-russe-orthodoxe-de-tunis/187264/, https://www.wikidata.org/wiki/Q16963422, https://www.wikidata.org/wiki/Q3585457

## vienna

- raw files: `Wien.osm.pbf`
- addresses in the scripts: https://viennachurch.at, https://www.google.com/maps/dir/?api=1&destination=, https://www.svenskakyrkan.se/wien, https://www.viennacommunitychurch.org

## warsaw

- raw files: `warsaw.osm.pbf`
- addresses in the scripts: http://localhost:8765/warsaw/, http://localhost:8765/warsaw/pl/, https://nominatim.openstreetmap.org/search?format=json&limit=1&countrycodes=pl&q=, https://www.google.com/maps/dir/?api=1&destination=

## yangon

- raw files: `ov.parquet`, `ovb.parquet`, `ovdiv2.parquet`, `rail.parquet`, `stations.parquet`
