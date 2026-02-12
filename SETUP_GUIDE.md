# Complete Setup Guide for Espacejeux Odds Scraper

## Issue: SSL Certificate Problem

The Espacejeux website (`miseojeuplus.espacejeux.com`) has an SSL configuration issue that prevents automated discovery scripts from accessing it. This is a known issue with legacy SSL/TLS configurations.

**Solution**: Use your web browser to manually discover the API endpoints (it's actually faster and more reliable).

## Step-by-Step Setup

### 1. Install Python Dependencies

```bash
cd "/Users/raphaelseveno/Desktop/Scrapper V2"

# Create virtual environment (if not done)
python3 -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Discover API Endpoints Using Browser (5 minutes)

#### Open the Website with DevTools

1. **Open Chrome or Firefox**
2. Navigate to: `https://miseojeuplus.espacejeux.com/sports/en/`
3. **Open DevTools**: Press `F12` or:
   - Mac: `Cmd + Option + I`
   - Windows/Linux: `Ctrl + Shift + I`
4. **Go to the Network tab**
5. **Clear existing entries** (trash icon)
6. **Filter by XHR** (click the "XHR" or "Fetch/XHR" button)

#### Find Live Events Endpoint

1. Click on **"Live"** or **"En direct"** on the website
2. Look in the Network tab for new requests
3. Find requests that look like `/api/...` or similar
4. Click on the request to see:
   - Request URL
   - Response (should be JSON with events data)
5. **Copy the path** (example: `/api/v2/sports/live`)

#### Find Pre-Match Events Endpoint

1. Click on a **sport** (like Soccer, Basketball)
2. Look for new API requests in Network tab
3. Find the one that returns upcoming events
4. **Copy the path** (example: `/api/v2/sports/1/events`)

#### Find Event Details Endpoint

1. **Click on a specific event/match**
2. Look for the API request that loads event details
3. Note the URL pattern (example: `/api/v2/events/123456`)
4. Replace the number with `{event_id}` when adding to config

#### Find Odds/Markets Endpoint

1. When viewing an event, look for requests loading odds
2. Find requests containing "odds" or "markets"
3. **Copy the pattern** (example: `/api/v2/events/123456/markets`)

### 3. Update config.json

Now edit your `config.json` file and update the endpoints section:

```json
{
  "endpoints": {
    "base_url": "https://miseojeuplus.espacejeux.com",
    "live_events": "/api/v2/sports/live",              // Your discovered path
    "prematch_events": "/api/v2/sports/events",        // Your discovered path
    "event_details": "/api/v2/events/{event_id}",      // Replace ID with {event_id}
    "odds_by_event": "/api/v2/events/{event_id}/markets", // Your discovered path
    "sports_list": "/api/v2/sports"                    // Your discovered path
  }
}
```

**Real Example** (these paths are examples - you need to find the actual ones):

Here's what actual endpoints might look like:
- Live: `/sportsbook/api/live/events`
- Prematch: `/sportsbook/api/events`
- Details: `/sportsbook/api/event/{event_id}`
- Odds: `/sportsbook/api/odds/{event_id}`

### 4. Test Your Configuration

Once you've updated config.json:

```bash
python main.py --mode test
```

You should see:
```
✓ LIVE: PASS
✓ PREMATCH: PASS
✓ SPORTS: PASS
```

If you see errors, the endpoint paths might be wrong. Go back to DevTools and double-check.

### 5. Fetch Data

```bash
# Fetch data once to test
python main.py --mode once --type both

# Check the output
ls data/live/
ls data/prematch/
```

### 6. Start Continuous Scraping

```bash
# Run continuously (polls every 15-30 seconds)
python main.py --mode poll
```

Press `Ctrl+C` to stop.

## Common Endpoint Patterns to Look For

When using DevTools, look for URLs containing:

### Live Events:
- `/live`
- `/inplay`
- `/in-play`
- `/live/events`
- `/events/live`

### Pre-Match Events:
- `/events`
- `/prematch`
- `/upcoming`
- `/fixtures`
- `/sports/{sport_id}/events`

### Event Details:
- `/event/{id}`
- `/events/{id}`
- `/match/{id}`
- `/game/{id}`

### Odds/Markets:
- `/odds`
- `/markets`
- `/betting`
- `/event/{id}/odds`
- `/event/{id}/markets`

### Sports List:
- `/sports`
- `/categories`
- `/leagues`

## Example Discovery Session

Here's what a successful discovery looks like:

1. **Open DevTools → Network → XHR Filter**
2. **Click "Soccer" on the website**
3. **See in Network tab**:
   ```
   GET https://miseojeuplus.espacejeux.com/api/v1/sports/1/events
   Status: 200
   Type: xhr
   ```
4. **Click on the request** → Preview tab shows JSON with events
5. **Copy the path**: `/api/v1/sports/1/events`
6. **Update config.json**:
   ```json
   "prematch_events": "/api/v1/sports/1/events"
   ```

7. **Repeat for other sections** (Live, Event Details, etc.)

## Troubleshooting

### "No data received" when testing

**Problem**: Endpoint URL is wrong

**Solution**:
1. Go back to browser DevTools
2. Click around the website
3. Watch the Network tab
4. Find the correct endpoint
5. Update config.json

### "HTTP 404" errors

**Problem**: Path doesn't exist or has typos

**Solution**:
- Double-check the path in DevTools
- Make sure you're copying the full path
- Check for API versioning (v1, v2, etc.)

### "HTTP 403" or "HTTP 401" errors

**Problem**: Missing headers or authentication

**Solution**:
1. In DevTools, click on a working request
2. Go to "Headers" tab
3. Copy important headers (especially `Authorization`, `X-*` headers)
4. Add them to `config.json` → `request_config` → `headers`

### Events show but no odds

**Problem**: Odds are loaded separately

**Solution**:
- Click on an event to see odds
- Find the API call that loads odds
- Update `odds_by_event` endpoint

## Tips for Success

1. **Clear Network tab** before each action - easier to see new requests
2. **Look for JSON responses** - these are API endpoints
3. **Ignore image/CSS requests** - filter by XHR/Fetch
4. **Check Response tab** - verify it contains the data you want
5. **Note query parameters** - some endpoints need `?live=true` etc.
6. **Test in browser first** - copy the URL and paste in browser to verify

## Alternative: Use CURL from DevTools

For any API request in DevTools:

1. **Right-click** on the request
2. **Copy** → **Copy as cURL**
3. **Paste in terminal** to test
4. **Extract the URL path** for config.json

Example:
```bash
curl 'https://miseojeuplus.espacejeux.com/api/v1/sports/live' \
  -H 'accept: application/json'
```

From this, your endpoint is: `/api/v1/sports/live`

## Need Help?

If you're stuck:

1. Share a screenshot of your DevTools Network tab
2. Share the config.json endpoints section
3. Share the error messages from `python main.py --mode test`

## Quick Reference: Complete Workflow

```bash
# 1. Discover endpoints (browser DevTools)
#    → Update config.json

# 2. Test
python main.py --mode test

# 3. Fetch once
python main.py --mode once --type both

# 4. Verify data
cat data/live/*.json | head -50

# 5. Start continuous scraping
python main.py --mode poll

# 6. Monitor logs
tail -f logs/scraper.log
```

---

**The browser method is actually the most reliable way to discover API endpoints, and you'll have them in about 5 minutes!**
