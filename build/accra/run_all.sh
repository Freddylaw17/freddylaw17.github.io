set -e
cd /tmp/acc/build
python3 areas.py >/tmp/acc/log_ar.txt
python3 churches.py >/tmp/acc/log_ch.txt
python3 webfam.py
python3 access.py >/tmp/acc/log_ac.txt
python3 build_d.py >/tmp/acc/log_bd.txt
python3 clean_web.py; python3 make_dl.py
