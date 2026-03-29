# openclaw-marktguru

OpenClaw skill for searching deals and weekly non-food offers from German stores via [MarktGuru](https://marktguru.de) API.

No API key or registration needed — keys are fetched automatically.

## Supported stores

Lidl, Aldi Nord, Rewe, Penny, Netto, Kaufland, OBI, toom, Hornbach, dm, Rossmann, Fressnapf, Globus Baumarkt — and any other store available on MarktGuru.

## Installation

Copy to your OpenClaw workspace skills folder:

```bash
cp -r openclaw-marktguru ~/.openclaw/workspace/skills/marktguru-deals
```

Or clone directly:

```bash
git clone https://github.com/chitney/openclaw-marktguru.git ~/.openclaw/workspace/skills/marktguru-deals
```

## Usage

### Search for a product

Ask your agent: *"Are there any deals on lawn mowers?"*

Or run directly:

```bash
python3 scripts/search-deals.py "Rasenmäher"
python3 scripts/search-deals.py "Terrassendielen" "80331"
```

### Weekly non-food overview

Ask your agent: *"What non-food deals are there this week?"*

Or run directly:

```bash
python3 scripts/weekly-deals.py
```

## Weekly cron setup

To get a weekly deals summary every Monday morning, add a system cron that collects data and triggers your OpenClaw agent:

**1. Create a wrapper script** (`weekly-deals-cron.sh`):

```bash
#!/bin/bash
SKILL_DIR=~/.openclaw/workspace/skills/marktguru-deals
OUT="/tmp/weekly-deals.txt"

# Collect data (no AI tokens used)
python3 "$SKILL_DIR/scripts/weekly-deals.py" > "$OUT" 2>/dev/null

# Trigger OpenClaw agent to summarize
openclaw cron run YOUR_CRON_JOB_ID
```

**2. Create an OpenClaw cron job** (disabled timer — triggered by system cron):

```bash
openclaw cron add \
  --name "weekly-deals" \
  --cron "0 6 * * 1" \
  --tz "Europe/Berlin" \
  --agent YOUR_AGENT \
  --channel telegram \
  --account YOUR_ACCOUNT \
  --to YOUR_CHAT_ID \
  --announce \
  --model openrouter/google/gemini-2.5-flash \
  --message 'Read /tmp/weekly-deals.txt and summarize non-food deals by store. Skip chocolate and seasonal candy. Short, in your language.'

# Disable the OpenClaw timer (system cron handles scheduling)
openclaw cron disable CRON_JOB_ID
```

**3. Add to system crontab** (`crontab -e`):

```
0 6 * * 1 /path/to/weekly-deals-cron.sh >> /tmp/weekly-deals.log 2>&1
```

This way the data collection runs in bash (zero AI tokens), and the agent only spends tokens on summarizing the results.

**Alternative — fully bash, no AI tokens:**

```bash
#!/bin/bash
# Send raw results directly to Telegram
RESULT=$(python3 /path/to/scripts/weekly-deals.py 2>/dev/null)
curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/sendMessage" \
    -F "chat_id=$CHAT_ID" \
    -F "text=🛒 $RESULT" > /dev/null
```

## Configuration

Edit `STORES` dict in `scripts/weekly-deals.py` to add/remove stores and set ZIP codes per store.

Edit `TARGET_PARENT_IDS` to change which categories to show. Set to `None` to show all offers including food. See `reference.md` for available category IDs.

Some stores have regional availability — if a store returns 0 results, try a different ZIP code. Run `scripts/fetch-reference.py YOUR_ZIP` to discover available stores.

## Requirements

- Python 3.8+
- Internet access to marktguru.de
- No API key needed

## How it works

MarktGuru aggregates weekly offers (Prospekte) from German retailers. The API keys are public and embedded in the marktguru.de frontend — this skill extracts them automatically.

The weekly deals script filters by non-food category IDs to show only relevant items like tools, garden supplies, clothing, electronics, etc.

## Disclaimer

This project uses the unofficial MarktGuru API. It is not affiliated with, endorsed by, or connected to MarktGuru or Bonial. Use at your own risk. The API may change or become unavailable at any time.

## License

MIT
