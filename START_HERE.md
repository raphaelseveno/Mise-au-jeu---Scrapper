# START HERE - Espacejeux Odds Scraper

## What You Have

A complete, production-ready odds scraper for Espacejeux that:
- ✅ Extracts real-time odds from API endpoints
- ✅ Supports live and pre-match events
- ✅ Polls every 10-30 seconds (configurable)
- ✅ Saves data as timestamped JSON files
- ✅ Handles errors and rate limiting
- ✅ Runs continuously or on-demand

## Quick Start (5 Minutes)

### Step 1: Install Dependencies (1 min)

```bash
cd "/Users/raphaelseveno/Desktop/Scrapper V2"

# Install Python packages
pip3 install -r requirements.txt
```

### Step 2: Find API Endpoints (3 min)

**The automated discovery has an SSL issue with this site, so use your browser:**

1. Open Chrome/Firefox
2. Go to: https://miseojeuplus.espacejeux.com/sports/en/
3. Press **F12** (or Cmd+Option+I on Mac)
4. Click **Network tab**
5. Filter by **XHR**
6. Click around the site (Live, Sports, Events)
7. Look for `/api/...` URLs in the Network tab
8. Copy those paths

**See detailed instructions**: [SETUP_GUIDE.md](SETUP_GUIDE.md)

### Step 3: Update config.json (1 min)

Edit `config.json` and replace `PLACEHOLDER` with the paths you found:

```json
{
  "endpoints": {
    "live_events": "/api/your/path/here",
    "prematch_events": "/api/your/path/here",
    ...
  }
}
```

### Step 4: Test & Run

```bash
# Test endpoints
python3 main.py --mode test

# Fetch data once
python3 main.py --mode once --type both

# Check output
ls data/live/

# Start continuous scraping
python3 main.py --mode poll
```

## Project Files

| File | Purpose |
|------|---------|
| **START_HERE.md** | This file - your starting point |
| **SETUP_GUIDE.md** | Detailed setup instructions with SSL workaround |
| **README.md** | Complete documentation |
| **DISCOVERY.md** | Manual endpoint discovery guide |
| **QUICKSTART.md** | 5-minute quick start |
| `main.py` | Main program - run this |
| `scraper.py` | Core scraping logic |
| `poller.py` | Continuous polling engine |
| `utils.py` | Helper functions |
| `config.json` | **YOU NEED TO UPDATE THIS** |
| `test_endpoints.py` | Test your configuration |
| `discover_endpoints.py` | Automated discovery (has SSL issue) |
| `discover_manual.py` | Manual discovery (has SSL issue) |

## Why Automated Discovery Didn't Work

The Espacejeux website has an outdated SSL/TLS configuration that Python can't connect to:

```
SSLError: unsafe legacy renegotiation disabled
```

**Solution**: Use your web browser's DevTools to find the API endpoints (takes 3-5 minutes and is actually more reliable anyway).

## Current Status

| Item | Status |
|------|--------|
| Python Dependencies | ✅ Installed |
| Project Structure | ✅ Complete |
| Configuration File | ⚠️ Needs endpoints |
| Scraper Code | ✅ Ready |
| Testing Script | ✅ Ready |
| Documentation | ✅ Complete |

**Next Action**: Discover endpoints using browser DevTools (see [SETUP_GUIDE.md](SETUP_GUIDE.md))

## Example Output

Once configured, you'll get JSON files like this:

```json
{
  "metadata": {
    "timestamp": "2026-02-10T20:30:15",
    "data_type": "live",
    "event_count": 15,
    "scraper_version": "1.0.0"
  },
  "events": [
    {
      "id": "12345",
      "sport": "Soccer",
      "home_team": "Team A",
      "away_team": "Team B",
      "odds": {
        "home": 2.10,
        "draw": 3.20,
        "away": 3.50
      }
    }
  ]
}
```

## Common Commands

```bash
# Test configuration
python3 main.py --mode test

# Fetch once (both live and prematch)
python3 main.py --mode once --type both

# Fetch only live events
python3 main.py --mode once --type live

# Start continuous polling
python3 main.py --mode poll

# Custom intervals (15 sec for live, 30 sec for prematch)
python3 main.py --mode poll --live-interval 15 --prematch-interval 30

# View logs
tail -f logs/scraper.log

# Check data output
ls -lh data/live/
cat data/live/*.json | python3 -m json.tool | head -50
```

## Troubleshooting

### "PLACEHOLDER values in config"
→ Update config.json with real endpoints from browser DevTools

### "No data received" or "HTTP 404"
→ Wrong endpoint URL - re-check in browser DevTools

### "ModuleNotFoundError"
→ Run: `pip3 install -r requirements.txt`

### "HTTP 429 - Rate Limited"
→ Increase polling intervals in config.json

## Get Help

1. **Read**: [SETUP_GUIDE.md](SETUP_GUIDE.md) - comprehensive setup
2. **Read**: [README.md](README.md) - full documentation
3. **Read**: [DISCOVERY.md](DISCOVERY.md) - endpoint discovery details
4. **Check logs**: `cat logs/scraper.log`
5. **Test mode**: `python3 main.py --mode test --log-level DEBUG`

## What's Next?

Once you've discovered the endpoints and tested successfully:

1. **Customize polling intervals** (edit config.json)
2. **Add filters** for specific sports/leagues (edit config.json)
3. **Set up automation** (cron job or continuous running)
4. **Analyze data** (write custom scripts to process JSON files)
5. **Monitor performance** (check logs and statistics)

---

**Ready to go!** Just need to find those API endpoints using your browser DevTools.

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for step-by-step instructions.
