# Espacejeux Real-Time Odds Scraper

A Python-based scraper for extracting real-time betting odds from the Espacejeux (Loto-Québec) sports betting platform. Supports both live and pre-match events with configurable polling intervals and automatic data storage.

## Features

- **Automated endpoint discovery** using Playwright browser automation
- **Real-time odds extraction** from API endpoints (not HTML scraping)
- **Dual mode support**: Live (in-play) and pre-match events
- **Async operations** using aiohttp for high performance
- **Configurable polling** intervals (10-30 seconds recommended)
- **Automatic data storage** as timestamped JSON files
- **Comprehensive error handling** with retry logic and rate limiting
- **Filtering capabilities** by sport, league, and odds range
- **Statistics tracking** for monitoring scraper performance
- **Multiple run modes**: continuous polling, single fetch, or endpoint testing

## Project Structure

```
Scrapper V2/
├── main.py                 # Main entry point with CLI
├── scraper.py              # Core scraper logic
├── poller.py               # Polling engine for continuous scraping
├── utils.py                # Utility functions
├── discover_endpoints.py   # Automated endpoint discovery (Playwright)
├── test_endpoints.py       # Endpoint testing script
├── config.json             # Configuration file
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variables template
├── DISCOVERY.md            # Guide for manual endpoint discovery
├── README.md               # This file
├── data/                   # Output directory
│   ├── live/              # Live events data
│   └── prematch/          # Pre-match events data
└── logs/                   # Log files
    └── scraper.log        # Application logs
```

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Internet connection
- Browser with DevTools (for API endpoint discovery)

## Installation

### 1. Clone or Download

If you have the project files, navigate to the directory:

```bash
cd "Scrapper V2"
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt

# Install Playwright browsers (required for automated discovery)
playwright install chromium
```

## Configuration

### Step 1: Discover API Endpoints

You have two options for discovering API endpoints:

#### Option A: Automated Discovery (Recommended)

Use the automated Playwright script to discover endpoints:

```bash
# Run with visible browser (watch it work)
python discover_endpoints.py

# Run in headless mode (faster, no GUI)
python discover_endpoints.py --headless

# Automatically update config.json with discovered endpoints
python discover_endpoints.py --headless --auto-update
```

The script will:
- Open the Espacejeux website
- Navigate and interact with the page
- Capture all API calls
- Categorize endpoints (live, prematch, odds, etc.)
- Save a detailed report to `endpoint_discovery_report.json`
- Optionally auto-update your `config.json`

#### Option B: Manual Discovery

If automated discovery doesn't work:

1. Read the detailed guide: **[DISCOVERY.md](DISCOVERY.md)**
2. Open https://miseojeuplus.espacejeux.com/sports/en/ in your browser
3. Open Developer Tools (F12)
4. Go to the Network tab
5. Navigate the site and look for API calls
6. Document the endpoint URLs you find

### Step 2: Update Configuration

Edit `config.json` and replace the `PLACEHOLDER` values with actual endpoint paths:

```json
{
  "endpoints": {
    "base_url": "https://miseojeuplus.espacejeux.com",
    "live_events": "/api/v1/live/events",          // Replace with real path
    "prematch_events": "/api/v1/prematch/events",  // Replace with real path
    "event_details": "/api/v1/event/{event_id}",   // Replace with real path
    "odds_by_event": "/api/v1/odds/{event_id}",    // Replace with real path
    "sports_list": "/api/v1/sports"                // Replace with real path
  }
}
```

### Step 3: Adjust Settings (Optional)

Customize other settings in `config.json`:

- **Polling intervals**: Adjust `live_interval_seconds` and `prematch_interval_seconds`
- **Data storage**: Configure output directory and file retention
- **Filters**: Add sport or league filters
- **Logging**: Set log level and rotation

## Usage

### Test Endpoints First

Before running the scraper, test that your discovered endpoints work:

```bash
python test_endpoints.py
```

This will:
- Test each configured endpoint
- Show response structure and data
- Validate that endpoints are accessible
- Help debug configuration issues

### Run Modes

#### 1. Continuous Polling (Default)

Continuously fetch odds at configured intervals:

```bash
python main.py --mode poll
```

This will run indefinitely until stopped (Ctrl+C).

#### 2. Single Fetch

Fetch data once and exit:

```bash
# Fetch both live and pre-match
python main.py --mode once --type both

# Fetch only live events
python main.py --mode once --type live

# Fetch only pre-match events
python main.py --mode once --type prematch
```

#### 3. Test Mode

Test all endpoints and show detailed results:

```bash
python main.py --mode test
```

### Advanced Options

```bash
# Override polling intervals
python main.py --mode poll --live-interval 10 --prematch-interval 20

# Use custom config file
python main.py --config my_config.json

# Change log level
python main.py --log-level DEBUG

# Fetch once without saving (for testing)
python main.py --mode once --type live --no-save

# Show statistics on exit
python main.py --mode once --type both --stats
```

### Running in Background

To run the scraper continuously in the background:

**On macOS/Linux:**

```bash
# Using nohup
nohup python main.py --mode poll > output.log 2>&1 &

# Using screen
screen -S odds_scraper
python main.py --mode poll
# Press Ctrl+A then D to detach
# Reconnect with: screen -r odds_scraper

# Using tmux
tmux new -s odds_scraper
python main.py --mode poll
# Press Ctrl+B then D to detach
# Reconnect with: tmux attach -t odds_scraper
```

**On Windows:**

```powershell
# Run as background job
Start-Process python -ArgumentList "main.py", "--mode", "poll" -NoNewWindow
```

## Output Data

### File Structure

Data is saved as timestamped JSON files:

```
data/
├── live/
│   ├── 20260210_143052_live.json
│   ├── 20260210_143107_live.json
│   └── ...
└── prematch/
    ├── 20260210_143052_prematch.json
    ├── 20260210_143122_prematch.json
    └── ...
```

### JSON Format

Each file contains:

```json
{
  "metadata": {
    "timestamp": "2026-02-10T14:30:52.123456",
    "data_type": "live",
    "event_count": 15,
    "scraper_version": "1.0.0",
    "source": "Espacejeux"
  },
  "events": [
    {
      // Event data structure depends on API response
      // This will contain odds, teams, scores, etc.
    }
  ]
}
```

## Monitoring

### Logs

Check logs for scraper activity:

```bash
# View latest logs
tail -f logs/scraper.log

# View logs with filtering
grep "ERROR" logs/scraper.log
grep "SUCCESS" logs/scraper.log
```

### Statistics

The scraper tracks various metrics:

- Total requests made
- Successful vs failed requests
- Rate limiting incidents
- Events fetched per poll
- Success rate

View statistics:

```bash
python main.py --mode once --type both --stats
```

## Troubleshooting

### Common Issues

#### 1. "Configuration file not found"

**Solution**: Ensure `config.json` exists in the same directory as `main.py`

#### 2. "PLACEHOLDER values in config"

**Solution**: Follow [DISCOVERY.md](DISCOVERY.md) to find real API endpoints

#### 3. "No data received" or "HTTP 404"

**Possible causes**:
- Incorrect endpoint URLs
- API structure changed
- Missing required parameters

**Solution**:
- Re-run endpoint discovery process
- Check browser DevTools for current API calls
- Run `python test_endpoints.py` to diagnose

#### 4. "HTTP 429 - Rate Limited"

**Solution**:
- Increase polling intervals in config.json
- Add longer delays between requests
- Check if you're making too many concurrent requests

#### 5. "HTTP 403 - Forbidden"

**Possible causes**:
- Missing required headers
- IP blocking
- Authentication required

**Solution**:
- Copy exact headers from browser DevTools
- Use different User-Agent
- Check if login is required

#### 6. Import errors

**Solution**:
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade

# Or install individually
pip install aiohttp requests python-dotenv jsonschema tenacity
```

### Debug Mode

Run with debug logging to see detailed information:

```bash
python main.py --mode test --log-level DEBUG
```

## Filtering Data

Configure filters in `config.json` to limit scraped data:

```json
{
  "filters": {
    "sports": ["soccer", "basketball"],  // Only these sports
    "leagues": ["NBA", "NHL"],            // Only these leagues
    "min_odds": 1.5,                      // Minimum odds value
    "max_odds": 10.0                      // Maximum odds value
  }
}
```

Leave arrays empty to fetch all data.

## Rate Limiting Best Practices

To avoid being blocked:

1. **Use reasonable intervals**: 10-30 seconds minimum
2. **Add delays**: Configure `rate_limit_delay` in config.json
3. **Respect cooldowns**: When rate-limited, wait before retrying
4. **Limit concurrency**: Don't make too many parallel requests
5. **Rotate user agents**: (Advanced) Use different user agent strings

## Data Analysis

Example Python script to analyze scraped data:

```python
import json
import glob
from datetime import datetime

# Load all live event files
files = glob.glob('data/live/*.json')

for file_path in files:
    with open(file_path, 'r') as f:
        data = json.load(f)

        timestamp = data['metadata']['timestamp']
        event_count = data['metadata']['event_count']

        print(f"[{timestamp}] {event_count} live events")

        # Analyze events
        for event in data['events']:
            # Your analysis logic here
            pass
```

## Automation

### Cron Job (Linux/macOS)

Run scraper at specific times:

```bash
# Edit crontab
crontab -e

# Add line to run every hour
0 * * * * cd /path/to/scrapper && /path/to/venv/bin/python main.py --mode once --type both

# Run continuously during business hours (9 AM - 5 PM)
0 9 * * * cd /path/to/scrapper && /path/to/venv/bin/python main.py --mode poll
0 17 * * * pkill -f "main.py --mode poll"
```

### Task Scheduler (Windows)

1. Open Task Scheduler
2. Create new task
3. Set trigger (schedule)
4. Set action: Run `python.exe` with arguments `main.py --mode poll`
5. Set working directory to project folder

## Security & Ethics

⚠️ **Important Reminders**:

- This scraper is for **personal, educational, or research use only**
- Respect the website's Terms of Service and `robots.txt`
- Do not overload servers with excessive requests
- Do not use scraped data for commercial purposes without permission
- Consider using official APIs if available
- Be aware of legal restrictions on web scraping in your jurisdiction

## Performance Optimization

### Tips for better performance:

1. **Async operations**: The scraper already uses async - don't block it with synchronous code
2. **Batch requests**: When fetching multiple sports, requests are made concurrently
3. **Compression**: Enable `compress_old_files` in config for storage savings
4. **Cleanup**: Set `max_files_per_directory` to automatically remove old data
5. **Selective scraping**: Use filters to reduce data volume

## Contributing

To extend or customize:

1. **Add new endpoints**: Update `config.json` and add methods to `scraper.py`
2. **Custom filters**: Modify `filter_data_by_config()` in `utils.py`
3. **New output formats**: Extend `save_json()` in `utils.py` to support CSV, etc.
4. **Notifications**: Implement in `poller.py` to send alerts on errors or events

## License

This project is provided as-is for educational purposes. Users are responsible for ensuring their use complies with all applicable laws and terms of service.

## Support

For issues or questions:

1. Check [DISCOVERY.md](DISCOVERY.md) for endpoint discovery help
2. Review logs in `logs/scraper.log`
3. Run `python test_endpoints.py` to diagnose issues
4. Enable DEBUG logging for detailed information

## Version History

### v1.0.0 (2026-02-10)
- Initial release
- Live and pre-match event scraping
- Async operations with aiohttp
- Configurable polling intervals
- JSON output with timestamps
- Comprehensive error handling
- Statistics tracking
- Multiple run modes

---

**Built with Python** | **Powered by aiohttp**
