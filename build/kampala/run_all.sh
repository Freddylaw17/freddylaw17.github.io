set -e
cd /tmp/kp/build
python3 areas.py >/tmp/kp/log_ar.txt
python3 churches.py >/tmp/kp/log_ch.txt
python3 access.py >/tmp/kp/log_ac.txt
python3 build_d.py >/tmp/kp/log_bd.txt
python3 clean_web.py; python3 make_dl.py
python3 page_en.py; cp /tmp/kp/site/en.html /home/user/freddylaw17.github.io/kampala/index.html
cd /home/user/freddylaw17.github.io
python3 tools/phone_fix.py kampala/index.html
export NODE_PATH=$(npm root -g)
node tools/seo_pages.js kampala
node tools/make_home_previews.js kampala
python3 -c "from PIL import Image;import sys;[Image.open(p).convert('RGB').quantize(128).save(p,optimize=True) for p in sys.argv[1:]]" previews/kampala.png
