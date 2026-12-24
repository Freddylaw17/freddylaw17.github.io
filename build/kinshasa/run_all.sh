set -e
cd /tmp/ks/build
python3 churches.py >/tmp/ks/log_ch.txt
python3 access.py >/tmp/ks/log_ac.txt
python3 build_d.py >/tmp/ks/log_bd.txt
python3 clean_web.py; python3 make_dl.py
python3 page_en.py >/tmp/ks/log_en.txt; cp /tmp/ks/site/en.html /root/site/kinshasa/index.html
python3 page_fr.py >/tmp/ks/log_fr.txt
cd /root/site; python3 /tmp/ks/build/lang_view.py kinshasa/index.html kinshasa/fr/index.html; python3 tools/phone_fix.py kinshasa/index.html kinshasa/fr/index.html
