# Mining Opportunity Discovery Engine (PARIVESH & MSTC Scraper)

An AI-powered discovery engine designed to automate the identification of new mining-related opportunities in India. 

🎯 **Objective**: Continuously monitor multiple online sources to find mining projects, auctions, and tenders, extracting structured data, and aggressively validating it to produce clean, business-ready sales leads.

## 🔍 Data Sources

1. **PARIVESH Portal**: Extracts Environmental Clearances (EC) for mining projects.
2. **MSTC Portal**: Monitors e-Auctions and tenders for minerals and coal.
3. **Google News RSS**: Fetches recent mining news (No API Key Required).
4. **Company Portals**: Scrapes press releases from major firms like **ONGC**, **Oil India**, and **Hindustan Zinc**.

## ⚙️ Features

- **Automated Scraping**: Uses Playwright for dynamic JS-rendered sites (PARIVESH) and BeautifulSoup for static pages and RSS feeds.
- **Intelligent Processing**: Filters specifically for mining-related keywords and suppresses noise (like CSR, Awards).
- **Advanced Refiner Agent (`refiner.py`)**: Cleans titles, strictly deduplicates entries via semantic similarity, infers accurate locations ("International", "Chhattisgarh") and missing company names ("Ministry of Mines (India)"), and caps outputs to 4-8 premium actionable leads.
- **Structured Data**: Normalizes all findings into a pristine, strict JSON format.
- **Workflow Ready**: Marks all new discoveries as "Pending Approval" or dynamic status based on actionability.

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- [Chromium](https://www.google.com/chrome/) (installed automatically via Playwright)

### Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/Prahants/parivesh-mstc-scraper.git
    cd parivesh-mstc-scraper
    ```

2.  **Set up Virtual Environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

        ```bash
    python -m venv venv
    venv\Scripts\Activate.ps1    
    ```

3.  **Install Dependencies**:
    ```bash
    pip install playwright beautifulsoup4 requests pydantic
    playwright install chromium
    ```

### Usage

Run the discovery engine to scrape opportunities:
```bash
python3 discovery_engine.py
```

Then, run the advanced refinement agent to clean, filter, and validate the dataset:
```bash
python3 refiner.py
```

## 📦 Output Format (JSON)

Refined opportunities are saved in `opportunities.json` in the following strict format:

```json
{
  "company_name": "JSW Steel",
  "project_name": "JSW Steel to Develop Coking Coal Mining Project in Mozambique",
  "location": "Mozambique",
  "state": "International",
  "mineral_type": "Coal",
  "project_type": "New Project",
  "status": "Announced",
  "date": "2026-03-18",
  "source": "https://news.google.com/..."
}
```

## Web dashboard (Vite + React)

The `web/` folder is a React + Vite UI with an industrial **landing page** (hero, glass nav, stats) and a **Latest intelligence** section that **fetches** repo-root `opportunities.json` and lists each **heading** (`project_name`) as a link to `source`.

```bash
cd web
npm install
npm run dev
```

`npm run build` runs `scripts/copy-opportunities.mjs` so `web/dist/opportunities.json` stays in sync with the repo root for `npm run preview`.

## Automation (scraper -> website)

Use `automation.py` to run the full pipeline repeatedly:

```bash
python automation.py --every-minutes 60
```

What it does each cycle:
- runs `discovery_engine.py`
- runs `refiner.py`
- copies fresh `opportunities.json` to `web/dist/opportunities.json` (if `web/dist` exists)

Useful flags:

```bash
python automation.py --run-once
python automation.py --every-minutes 30
python automation.py --every-minutes 60 --news-key YOUR_KEY
```

For live UI updates, the React app now refetches `opportunities.json` every 2 minutes.

## 🚨 Control Step
All opportunities are actively categorized with an actionable status (e.g., **"Announced"**, **"Approved"**, **"Tender Open"**) but ultimately serve as validated business leads. No automated sales actions are taken without manual verification in the CRM pipeline.

---
*Created for automated mining opportunity discovery and early-stage sales workflows.*
