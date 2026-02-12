# NHL API Discovery Guide

## What We've Discovered So Far

Based on our analysis, the Espacejeux NHL betting site uses the following API infrastructure:

### Base URLs
- **Main Site**: `https://miseojeuplus.espacejeux.com`
- **Content API**: `https://content.mojp-sgdigital-jel.com/content-service/api/v1/q`

### Key API Endpoints Discovered

1. **Drilldown Tree** (Navigation Structure)
   ```
   GET /content-service/api/v1/q/drilldown-tree
   Parameters:
     - drilldownNodeIds: 2 (Sports root)
     - eventState: OPEN_EVENT
     - lang: fr-CA
     - channel: I
   ```

   **NHL Node ID**: 574
   **Ice Hockey Node ID**: 8

2. **Localization** (UI Translations)
   ```
   GET /content-service/api/v1/q/localisation
   ```

## How to Find the Events API (Manual Method)

Since the automated browser capture had issues, here's how to manually discover the events API:

### Step 1: Open Browser DevTools

1. Open Chrome or Firefox
2. Press `F12` or `Cmd+Option+I` (Mac) to open DevTools
3. Go to the **Network** tab
4. Filter by **XHR** or **Fetch** requests

### Step 2: Visit the NHL Page

1. Navigate to: `https://miseojeuplus.espacejeux.com/sports/ice-hockey/nhl`
2. Watch the Network tab for API requests

### Step 3: Identify Events API

Look for requests to `content.mojp-sgdigital-jel.com` that:
- Return JSON data
- Have a large response size (>10KB)
- Contain paths like:
  - `/events`
  - `/event-groups`
  - `/filtered-event-list`
  - `/grouped-event-list`
  - `/featured-events`

### Step 4: Examine the Request

When you find a promising request:
1. Click on it in the Network tab
2. Go to the **Headers** tab
3. Copy the:
   - Request URL
   - Query String Parameters
4. Go to the **Response** tab
5. Check if it contains NHL game data (teams, odds, etc.)

### Step 5: Test the API

Once you find the correct endpoint, note down:
- **Endpoint path**: `/content-service/api/v1/q/SOMETHING`
- **Required parameters**: e.g., `drilldownTagIds=574`
- **Response structure**: Where are events located in the JSON?

## Expected Response Structure

Based on typical sportsbook APIs, look for JSON responses with structures like:

```json
{
  "data": {
    "events": [...],
    "eventGroups": [...],
    or
    "items": [...]
  }
}
```

Each event should contain:
- Event ID
- Teams/participants
- Start time
- Markets/odds
- Status (live, upcoming, etc.)

## Common Parameter Patterns

Try these parameter combinations:

```
?drilldownTagIds=574&eventState=OPEN_EVENT&lang=fr-CA&channel=I
?drilldownTagIds=8&eventState=OPEN_EVENT&lang=fr-CA&channel=I
?nodeId=574&lang=fr-CA&channel=I
?sportId=8&lang=fr-CA&channel=I
```

## Next Steps

After you find the correct endpoint:

1. Share the endpoint URL and parameters with me
2. Share a sample of the JSON response structure
3. I'll build a complete scraper based on that information

## Alternative: Direct Testing

You can also try these URLs directly in your browser:

1. https://content.mojp-sgdigital-jel.com/content-service/api/v1/q/event-groups?drilldownTagIds=574&lang=fr-CA&channel=I
2. https://content.mojp-sgdigital-jel.com/content-service/api/v1/q/events?drilldownTagIds=574&lang=fr-CA&channel=I&eventState=OPEN_EVENT
3. https://content.mojp-sgdigital-jel.com/content-service/api/v1/q/grouped-event-list?drilldownTagIds=574&lang=fr-CA&channel=I

(Note: Some of these might return 500 errors as we discovered, but try them anyway)

## What to Look For

When you visit the NHL page, you should see actual games listed like:
- "Montreal Canadiens vs Toronto Maple Leafs"
- With odds displayed (e.g., 1.85, 2.10, etc.)

The API request that loads this data is what we need!
