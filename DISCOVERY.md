# API Endpoint Discovery Guide for Espacejeux

This guide explains how to discover and configure the API endpoints used by Espacejeux (Loto-Québec) sports betting platform.

## Overview

Espacejeux doesn't provide public API documentation, so we need to reverse-engineer their endpoints by monitoring network traffic in the browser.

## Step-by-Step Discovery Process

### 1. Open Browser Developer Tools

1. Navigate to https://miseojeuplus.espacejeux.com/sports/en/
2. Open Developer Tools:
   - **Chrome/Edge**: Press `F12` or `Ctrl+Shift+I` (Windows) / `Cmd+Option+I` (Mac)
   - **Firefox**: Press `F12` or `Ctrl+Shift+I` (Windows) / `Cmd+Option+I` (Mac)
3. Go to the **Network** tab
4. Clear existing entries (trash icon)

### 2. Identify API Calls

#### For Live Events:
1. Click on "Live" or "In-Play" section on the website
2. Look for XHR/Fetch requests in the Network tab
3. Filter by "XHR" or "Fetch" to see only API calls
4. Common patterns to look for:
   - `/api/live`
   - `/api/events/live`
   - `/api/sports/live`
   - `/feed/live`
   - Endpoints containing "live", "inplay", or "in-play"

#### For Pre-Match Events:
1. Navigate to upcoming events or specific sports
2. Monitor XHR/Fetch requests
3. Look for patterns like:
   - `/api/events`
   - `/api/prematch`
   - `/api/sports/{sport_id}`
   - `/api/fixtures`

#### For Odds Data:
1. Click on a specific event to view odds
2. Watch for requests containing:
   - `/api/odds`
   - `/api/markets`
   - `/api/event/{event_id}`
   - Responses with betting lines, spreads, totals

### 3. Analyze Request Details

For each relevant endpoint, document:

#### Request URL:
```
Example: https://miseojeuplus.espacejeux.com/api/v1/sports/events/live
```

#### Request Method:
- Usually `GET` for reading data

#### Request Headers:
Important headers to capture:
- `User-Agent`: Browser identification
- `Accept`: Content type (usually `application/json`)
- `Accept-Language`: Language preference
- `Referer`: Source page
- `Origin`: Website origin
- `Authorization`: (if present) - authentication token
- Custom headers: Any `X-*` headers

#### Query Parameters:
Example:
```
?sport=soccer&market=moneyline&status=live
```

#### Response Format:
- Right-click on the request
- Select "Copy" → "Copy Response"
- Save to a file to analyze the JSON structure

### 4. Test the Endpoint

Once you've identified an endpoint:

1. Right-click on the request in DevTools
2. Select "Copy" → "Copy as cURL"
3. Test in terminal or use the `test_endpoints.py` script

Example cURL command:
```bash
curl 'https://miseojeuplus.espacejeux.com/api/sports/events/live' \
  -H 'User-Agent: Mozilla/5.0' \
  -H 'Accept: application/json' \
  -H 'Referer: https://miseojeuplus.espacejeux.com/'
```

### 5. Update Configuration

Add discovered endpoints to `config.json`:

```json
{
  "endpoints": {
    "base_url": "https://miseojeuplus.espacejeux.com",
    "live_events": "/api/sports/events/live",
    "prematch_events": "/api/sports/events",
    "event_details": "/api/event/{event_id}",
    "odds": "/api/odds/{event_id}"
  },
  "headers": {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://miseojeuplus.espacejeux.com/",
    "Origin": "https://miseojeuplus.espacejeux.com"
  }
}
```

## Common Endpoint Patterns

Based on typical sports betting platforms, here are patterns to search for:

### Sports List:
- `/api/sports`
- `/api/categories`

### Events by Sport:
- `/api/sports/{sport_id}/events`
- `/api/events?sport={sport_id}`

### Live Events:
- `/api/live` or `/api/live/events`
- `/feed/live`
- WebSocket endpoints (ws:// or wss://)

### Event Details:
- `/api/event/{event_id}`
- `/api/events/{event_id}/markets`

### Odds/Markets:
- `/api/odds/{event_id}`
- `/api/markets/{market_id}`
- `/api/events/{event_id}/odds`

## WebSocket Support

Some platforms use WebSockets for real-time updates:

1. In Network tab, filter by "WS" (WebSocket)
2. Look for connections like `wss://...`
3. Click on the connection to see messages
4. Document the connection URL and message format

## Tips for Success

1. **Monitor while interacting**: Click around the site and watch network traffic
2. **Check different sports**: Different sports might use different endpoints
3. **Compare live vs pre-match**: They often use separate APIs
4. **Look for pagination**: Large datasets might require page/limit parameters
5. **Rate limiting**: Note if there are rate limit headers in responses
6. **Authentication**: Check if login is required for certain data

## Troubleshooting

### Endpoint returns 403/401:
- Missing required headers
- Authentication token needed
- IP blocking/rate limiting

### Endpoint returns 404:
- URL might be dynamic (contains IDs)
- Parameters might be required

### Data structure different than expected:
- Endpoint might be versioned (v1, v2)
- Different endpoints for different data types

## Next Steps

After discovering endpoints:

1. Update `config.json` with all URLs and headers
2. Run `python test_endpoints.py` to validate
3. Start the scraper with `python main.py`
4. Monitor `logs/scraper.log` for any issues

## Security & Ethics

⚠️ **Important Reminders:**
- Only use this scraper for personal, educational, or research purposes
- Respect the website's `robots.txt` and Terms of Service
- Implement rate limiting to avoid overloading servers
- Do not use scraped data for commercial purposes without permission
- Consider using official APIs if available

## Example Discovery Session

Here's what a typical discovery session looks like:

1. Open https://miseojeuplus.espacejeux.com/sports/en/
2. Open DevTools → Network tab
3. Click "Soccer" or any sport
4. See request: `GET /api/v2/sports/1/events`
5. Click on an event
6. See request: `GET /api/v2/events/12345/markets`
7. Document both endpoints in config.json
8. Test with curl or test script
9. Run scraper!

## Support

If you encounter issues during discovery:
1. Check the browser console for errors
2. Verify you're not being rate-limited
3. Try different sports/events
4. Check if the site requires login for certain data
5. Look for API version changes in the URLs
