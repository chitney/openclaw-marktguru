#!/usr/bin/env python3
"""Weekly non-food deals from German discount stores via MarktGuru API.
No API key needed — keys are fetched automatically from marktguru.de.

Edit STORES dict below to configure which stores to check and their ZIP codes.
Some stores have regional availability — use the ZIP where the store is found.
"""
import json, re, sys
from datetime import datetime, timezone
from urllib.request import Request, urlopen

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

# ============================================================
# CONFIGURE: stores and their ZIP codes
# Some stores are only available in certain regions.
# Use the ZIP code where the store has offers.
# ============================================================
STORES = {
    "lidl": "10115",
    "aldi-nord": "10115",
    "rewe": "10115",
    "penny": "10115",
    "netto-marken-discount": "10115",
    "kaufland": "10115",
    "obi": "10115",
    "toom-baumarkt": "10115",
    "hornbach": "10115",
    "dm-drogerie-markt": "10115",
    "rossmann": "10115",
    "fressnapf": "10115",
    "globus-baumarkt": "10115",
}

# ============================================================
# CONFIGURE: target category parent IDs
# Current setting: non-food categories only.
# See reference.md or run fetch-reference.py for full list.
# To show ALL offers, set TARGET_PARENT_IDS = None
# ============================================================
TARGET_PARENT_IDS = {
    3,    # Heimtextilien
    5,    # Spielzeug & Kinder
    6,    # Radsport
    10,   # Gesundheit & Pflege
    11,   # Bücher & Medien
    12,   # Batterien & Elektro
    14,   # Motorräder & Fahrzeuge
    19,   # Gartenmöbel
    26,   # Pavillons & Outdoor
    28,   # Garten
    29,   # Radsport
    50,   # Haushalt & Reinigung
    53,   # Pflanzen & Garten
    85,   # Tierbedarf
    94,   # Bekleidung
    95,   # Schuhe
    97,   # Möbel
    122,  # Computer & Laptops
    124,  # TV & Elektronik
    126,  # Düfte & Kosmetik
    129,  # Reise & Koffer
    137,  # Körperpflege
    142,  # Grills
    143,  # Haushaltswaren
    144,  # Deko
    382,  # Elektrowerkzeug
    383,  # Handwerkzeug
    386,  # Gartengeräte
    392,  # Elektroinstallation
    398,  # Küchengeräte & Geräte
    415,  # Grillzubehör
    427,  # Damen Bekleidung
    428,  # Herren Bekleidung
}

now = datetime.now(timezone.utc)

for store, zipcode in STORES.items():
    display = store.replace("-", " ").title()
    url = f"https://api.marktguru.de/api/v1/offers/search?as=web&limit=300&offset=0&zipCode={zipcode}&q={store}"
    req = Request(url, headers={"x-apikey": AK, "x-clientkey": CK})

    try:
        data = json.loads(urlopen(req).read())
    except Exception:
        print(f"{display}: error")
        print()
        continue

    items = []
    for item in (data.get("results") or []):
        valid = any(
            datetime.fromisoformat(vd["to"].replace("Z", "+00:00")) > now
            for vd in item.get("validityDates", [])
        )
        if not valid:
            continue
        cat_parents = set(
            c.get("parentId")
            for c in item.get("categories", [])
            if c.get("parentId")
        )
        if TARGET_PARENT_IDS and not cat_parents & TARGET_PARENT_IDS:
            continue
        name = (item.get("product") or {}).get("name", "Unknown")
        price = item.get("price", "")
        old_price = item.get("oldPrice", "")
        cats = ", ".join(c.get("name", "") for c in item.get("categories", []))
        line = f"- {name}"
        if price:
            line += f" {price} EUR"
        if old_price:
            line += f" (was {old_price})"
        if cats:
            line += f" [{cats}]"
        items.append(line)

    print(f"{display} ({len(items)} non-food):")
    if items:
        for i in items[:20]:
            print(i)
    else:
        print("- keine Aktionen")
    print()
