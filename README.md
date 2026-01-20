# Cinemateket ICS Scraper

This script downloads and merges movie screening calendar events (.ics files) from the Swedish Film Institute’s Cinemateket Stockholm program pages.

It extracts all individual iCal links from a given program page, cleans invalid fields, and merges all events into a single calendar file.

---

## Features

- Scrape all `.ics` links from a Cinemateket program page  
- Download each event as a local `.ics` file  
- Remove invalid `GEO` fields  
- Merge all events into one clean calendar file  
- Auto-generate safe filenames from movie titles  

---

## Requirements

- Python 3.8+
- Dependencies:

```bash
pip install requests beautifulsoup4
