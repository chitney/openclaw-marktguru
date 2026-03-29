#!/usr/bin/env python3
"""Search for deals across all stores by product name via MarktGuru API.
Usage: search-deals.py <query> [zip]
Example: search-deals.py Terrassendielen 80331

No API key needed — keys are fetched automatically from marktguru.de.
"""
import json, re, sys
from datetime import datetime, timezone
from urllib.request import Request, urlopen
from urllib.parse import quote

if len(sys.argv) < 2:
    print("Usage: search-deals.py <query> [zip]")
    sys.exit(1)

query = sys.argv[1]
zipcode = sys.argv[2] if len(sys.argv) > 2 else "10115"

# Get API keys from marktguru.de (no registration needed)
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
    print("ERROR: Could not fetch API keys from marktguru.de")
    sys.exit(1)

url = f"https://api.marktguru.de/api/v1/offers/search?as=web&limit=50&offset=0&zipCode={zipcode}&q={quote(query)}"
req = Request(url, headers={"x-apikey": AK, "x-clientkey": CK})
data = json.loads(urlopen(req).read())

total = data.get("totalResults", 0)
now = datetime.now(timezone.utc)

print(f'Search: "{query}" (ZIP {zipcode}, {total} results)')
print()

if not data.get("results"):
    print("Nothing found.")
    sys.exit(0)

for item in (data.get("results") or []):
    valid = any(datetime.fromisoformat(vd["to"].replace("Z", "+00:00")) > now for vd in item.get("validityDates", []))
    if not valid:
        continue

    name = (item.get("product") or {}).get("name", "Unknown")
    price = item.get("price", "")
    old_price = item.get("oldPrice", "")
    desc = item.get("description", "") or ""
    store = ", ".join(a.get("name", "") for a in item.get("advertisers", []))
    valid_to = ""
    for vd in item.get("validityDates", []):
        valid_to = vd["to"][:10]

    line = f"- [{store}] {name}"
    if price:
        line += f" — {price} EUR"
    if old_price:
        line += f" (was {old_price})"
    if valid_to:
        line += f" (bis {valid_to})"
    if desc and len(desc) < 100:
        line += f"\n  {desc}"

    print(line)
