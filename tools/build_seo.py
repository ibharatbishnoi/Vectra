#!/usr/bin/env python3
"""Generate sitemap.xml and robots.txt for the single-page catalogue (/p/<id> rewrites to /index.html).

Run from the project root, then commit and push:
    python3 tools/build_seo.py            # uses products.json
    python3 tools/build_seo.py --live     # uses your live Supabase product list (needs internet)
"""
import json, re, sys, urllib.request, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = (ROOT / "config.js").read_text(encoding="utf-8")
SITE = (re.search(r'VECTRA_SITE_URL\s*=\s*"([^"]+)"', cfg) or [None, "https://vectra-enterprises.vercel.app"])[1].rstrip("/")

def live_products():
    url = re.search(r'url:\s*"([^"]+)"', cfg)[1]; key = re.search(r'anonKey:\s*"([^"]+)"', cfg)[1]
    req = urllib.request.Request(f"{url}/rest/v1/products?select=id&active=eq.true&order=id&limit=3000", headers={"apikey": key, "Authorization": f"Bearer {key}"})
    return json.load(urllib.request.urlopen(req, timeout=20))

if "--live" in sys.argv:
    products = live_products()
else:
    with open(ROOT / "products.json", encoding="utf-8") as fh:
        products = [p for p in json.load(fh)["products"] if p.get("active") is not False]

today = datetime.date.today().isoformat()
urls = [SITE + "/", SITE + "/privacy", SITE + "/terms"] + [f'{SITE}/p/{p["id"]}' for p in products]
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    + "</urlset>\n",
    encoding="utf-8",
)
(ROOT / "robots.txt").write_text(
    f"User-agent: *\nDisallow: /admin\nDisallow: /track\nSitemap: {SITE}/sitemap.xml\n",
    encoding="utf-8",
)
print(f"Generated sitemap.xml ({len(urls)} URLs) and robots.txt for {SITE}")
