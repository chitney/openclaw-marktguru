#!/usr/bin/env python3
"""Fetch available stores and categories from MarktGuru API for your area.
Usage: fetch-reference.py [zip] [output_file]
Example: fetch-reference.py 10115 reference.md
"""
import json, re, sys
from urllib.request import Request, urlopen

zipcode = sys.argv[1] if len(sys.argv) > 1 else "10115"
output = sys.argv[2] if len(sys.argv) > 2 else None

# Get API keys
html = urlopen("https://marktguru.de").read().decode()
AK = CK = None
for m in re.findall(r'<script type="application/json">(.*?)</script>', html, re.DOTALL):
    try:
        d = json.loads(m)
        if "config" in d:
            AK = d["config"]["apiKey"]
            CK = d["config"]["clientKey"]
    except:
        pass

if not AK:
    print("ERROR: Could not fetch API keys")
    sys.exit(1)

# Get all stores nearby
url = f"https://api.marktguru.de/api/v1/advertisers?zipCode={zipcode}&limit=500"
req = Request(url, headers={"x-apikey": AK, "x-clientkey": CK})
data = json.loads(urlopen(req).read())

stores = []
for item in (data.get("results") or []):
    name = item.get("data", {}).get("name", "")
    uid = item.get("id", "")
    if name:
        stores.append(name)

# Get categories from offers
cats = {}
queries = ["lidl", "aldi", "rewe", "kaufland", "obi", "toom", "rossmann", "dm", "penny", "netto"]
for q in queries:
    url = f"https://api.marktguru.de/api/v1/offers/search?as=web&limit=100&offset=0&zipCode={zipcode}&q={q}"
    req = Request(url, headers={"x-apikey": AK, "x-clientkey": CK})
    try:
        data = json.loads(urlopen(req).read())
        for item in (data.get("results") or []):
            for c in item.get("categories", []):
                cats[(c.get("id"), c.get("parentId"))] = c.get("name", "")
    except:
        pass

# Output
out = f"# MarktGuru Reference (ZIP {zipcode})\n\n"
out += f"## Stores ({len(stores)} available)\n\n"
for s in sorted(stores):
    out += f"- {s}\n"

out += f"\n## Categories ({len(cats)} found)\n\n"
out += "| ID | Parent | Name |\n|---|---|---|\n"
for (cid, pid), name in sorted(cats.items(), key=lambda x: (x[0][1] or 0, x[0][0])):
    out += f"| {cid} | {pid} | {name} |\n"

if output:
    with open(output, "w") as f:
        f.write(out)
    print(f"Saved to {output}: {len(stores)} stores, {len(cats)} categories")
else:
    print(out)
