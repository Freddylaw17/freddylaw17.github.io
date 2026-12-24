set -e
cd /tmp/ba && python3 build/page_en.py | tail -1 && python3 build/page_es.py | tail -1
cd /home/user/site && cp /tmp/ba/site/en.html buenos-aires/index.html && cp /tmp/ba/site/es.html buenos-aires/es/index.html
python3 /mnt/project-files/phone-ux-fix/phone_fix.py buenos-aires/index.html buenos-aires/es/index.html
node tools/seo_pages.js buenos-aires | tail -2 && node tests/seo_check.js | tail -1
