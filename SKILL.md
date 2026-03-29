---
name: marktguru-deals
description: Search for deals and weekly non-food offers from German stores via MarktGuru API. Supports Lidl, Aldi, Rewe, Penny, Netto, Kaufland, OBI, toom, Hornbach, Rossmann, dm, Fressnapf, Globus Baumarkt.
tags: [shopping, deals, search, germany]
permissions: [shell]
---

# MarktGuru Deals

Search for deals and weekly offers from German discount stores via MarktGuru API. No API key needed — keys are fetched automatically from marktguru.de.

## Search for a product or category
```
exec scripts/search-deals.py "QUERY" [ZIP]
```

Use for any question like "find X", "is there X on sale", "deals on X", "where can I buy X cheap".
Searches ALL stores, ALL categories (food AND non-food).

Default ZIP: 10115 (Berlin). Override with second argument.

Examples:
- `scripts/search-deals.py "Rasenmäher"` — lawn mowers
- `scripts/search-deals.py "Terrassendielen" "80331"` — decking in Munich
- `scripts/search-deals.py "Bosch"` — specific brand

## Weekly non-food overview
```
exec scripts/weekly-deals.py
```

Shows non-food items from all configured stores. Edit `STORES` dict in the script to add/remove stores and set ZIP codes per store.

## IMPORTANT
- ALWAYS translate search query to GERMAN before running. API is German-only.
- Example: user says "lawn mower" → run `search-deals.py "Rasenmäher"`
