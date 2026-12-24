set -e
cd /tmp/dar
python3 build/wards.py >log_w.txt
python3 build/areas.py >log_a.txt
python3 build/churches_dar.py >log_ch.txt
python3 build/access_dar.py >log_ac.txt
python3 build/build_d_dar.py >log_bd.txt
python3 build/clean_web_dar.py; python3 build/make_dl_dar.py
python3 build/page_en_dar.py | tail -1
python3 build/page_sw_dar.py | tail -1
cd /home/user/site
python3 tools/phone_fix.py dar-es-salaam/index.html dar-es-salaam/sw/index.html
