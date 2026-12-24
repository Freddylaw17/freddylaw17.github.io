set -e
cd /tmp/ca/build && python3 ca_page.py && python3 ca_assemble.py
cd /home/user/freddylaw17.github.io && python3 tools/phone_fix.py caracas/index.html caracas/es/index.html && node tools/seo_pages.js caracas
