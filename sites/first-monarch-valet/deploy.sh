#!/usr/bin/env bash
# Deploy firstmonarchvalet.com: S3 bucket firstmonarchvalet-site behind CloudFront.
# Rebuilds dist/ from build.py, uploads with per-type Cache-Control, invalidates pages.
# Run from this folder: ./deploy.sh
# _headers and _redirects are Netlify files and are not uploaded; on CloudFront the
# router function (firstmonarchvalet-router) handles clean URLs, and the Bolt app
# paths (/ticket/*, /admin, ...) get their own cache behaviors pointed at the app's origin.
set -euo pipefail
cd "$(dirname "$0")"
export MSYS_NO_PATHCONV=1
BUCKET=s3://firstmonarchvalet-site
DIST=${FMV_DIST:-E3PQ6PZUHBT9MN}

python build.py

aws s3 sync dist "$BUCKET" --delete --exclude "*" --include "*.html" \
  --content-type "text/html; charset=utf-8" --cache-control "public, max-age=0, must-revalidate"
# CSS/JS are linked with ?v=<hash of their contents> (build.py), so they can be cached for a year.
aws s3 sync dist/css "$BUCKET/css" --delete --content-type "text/css; charset=utf-8" --cache-control "public, max-age=31536000, immutable"
aws s3 sync dist/js "$BUCKET/js" --delete --content-type "text/javascript; charset=utf-8" --cache-control "public, max-age=31536000, immutable"
aws s3 sync dist/fonts "$BUCKET/fonts" --delete --content-type "font/woff2" --cache-control "public, max-age=31536000, immutable"
aws s3 sync dist/img "$BUCKET/img" --delete --cache-control "public, max-age=2592000"
aws s3 sync dist/video "$BUCKET/video" --delete --content-type "video/mp4" --cache-control "public, max-age=2592000"
aws s3 cp dist/favicon.ico "$BUCKET/favicon.ico" --cache-control "public, max-age=2592000"
aws s3 cp dist/robots.txt "$BUCKET/robots.txt" --content-type "text/plain; charset=utf-8" --cache-control "public, max-age=3600"
KEY=$(python -c "import re;print(re.search(r'\"indexnow_key\": \"([0-9a-f]+)\"',open('build.py',encoding='utf-8').read()).group(1))")
aws s3 cp "dist/$KEY.txt" "$BUCKET/$KEY.txt" --content-type "text/plain; charset=utf-8" --cache-control "public, max-age=86400"
aws s3 cp dist/sitemap.xml "$BUCKET/sitemap.xml" --content-type "application/xml" --cache-control "public, max-age=3600"

aws cloudfront create-invalidation --distribution-id "$DIST" --paths "/*" --query "Invalidation.Id" --output text
# Tell IndexNow (Bing and partners) about every page in the sitemap.
python - "$KEY" <<'PY'
import json, re, sys, urllib.request
urls = re.findall(r"<loc>([^<]+)</loc>", open("dist/sitemap.xml", encoding="utf-8").read())
body = json.dumps({"host": "firstmonarchvalet.com", "key": sys.argv[1], "keyLocation": f"https://firstmonarchvalet.com/{sys.argv[1]}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    print("IndexNow:", urllib.request.urlopen(req, timeout=20).status, f"({len(urls)} URLs)")
except Exception as e:
    print("IndexNow ping failed (site still deployed):", e)
PY
echo "Deployed."
