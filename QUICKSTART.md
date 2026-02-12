# Quick Start Guide

Get up and running with the Espacejeux odds scraper in 5 minutes!

## Step 1: Install Dependencies

```bash
cd "Scrapper V2"

# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# OR: venv\Scripts\activate  # Windows

# Install packages
pip install -r requirements.txt

# Install Playwright browser
playwright install chromium
```

## Step 2: Discover API Endpoints (Automated)

Run the automated discovery script:

```bash
# Option 1: Watch it work (visible browser)
python discover_endpoints.py

# Option 2: Fast mode (headless + auto-update config)
python discover_endpoints.py --headless --auto-update
```

This will:
- ✓ Open Espacejeux website
- ✓ Click around to find API endpoints
- ✓ Save discoveries to `endpoint_discovery_report.json`
- ✓ Update `config.json` automatically (with --auto-update)

## Step 3: Test the Endpoints

Verify everything works:

```bash
python main.py --mode test
```

You should see:
```
✓ LIVE: PASS
✓ PREMATCH: PASS
✓ SPORTS: PASS
```

## Step 4: Run the Scraper

### Option A: Fetch data once

```bash
python main.py --mode once --type both
```

Check the `data/` folder for JSON files!

### Option B: Continuous polling

```bash
python main.py --mode poll
```

This runs forever, fetching odds every 15-30 seconds. Press Ctrl+C to stop.

## Troubleshooting

### "No API requests were captured"

The website might have changed. Try:
1. Manual discovery - see [DISCOVERY.md](DISCOVERY.md)
2. Check if the website is accessible
3. Try running without headless: `python discover_endpoints.py`

### "PLACEHOLDER values in config"

Run the discovery script with auto-update:
```bash
python discover_endpoints.py --headless --auto-update
```

### "Import errors"

Make sure you're in the virtual environment:
```bash
source venv/bin/activate  # macOS/Linux
pip install -r requirements.txt
playwright install chromium
```

## What's Next?

- **Customize intervals**: Edit `config.json` → `polling` section
- **Add filters**: Edit `config.json` → `filters` section
- **View logs**: `tail -f logs/scraper.log`
- **Analyze data**: Check JSON files in `data/live/` and `data/prematch/`

## Full Documentation

See [README.md](README.md) for complete documentation.

---

**Need help?** Check the logs in `logs/scraper.log` or run with `--log-level DEBUG`
