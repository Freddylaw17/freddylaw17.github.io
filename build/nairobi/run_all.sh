set -e
cd /tmp/nb/build
python3 churches.py >/tmp/nb/log_ch.txt
python3 access.py >/tmp/nb/log_ac.txt
python3 build_d.py >/tmp/nb/log_bd.txt
python3 clean_web.py; python3 make_dl.py
python3 page_en.py; cp /tmp/nb/site/en.html /home/user/site/nairobi/index.html
python3 page_sw.py
cd /home/user/site
python3 /tmp/nb/build/lang_view.py nairobi/index.html nairobi/sw/index.html
python3 /mnt/project-files/phone-ux-fix/phone_fix.py nairobi/index.html nairobi/sw/index.html
export NODE_PATH=$(npm root -g)
node tools/seo_pages.js nairobi
node tools/make_home_previews.js nairobi
python3 -c "from PIL import Image;import sys;[Image.open(p).convert('RGB').quantize(128).save(p,optimize=True) for p in sys.argv[1:]]" previews/nairobi.png
