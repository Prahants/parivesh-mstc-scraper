# Mining Opportunity Discovery Engine (PARIVESH & MSTC Scraper)

An AI-powered discovery engine designed to automate the identification of new mining-related opportunities in India. 

🎯 **Objective**: Continuously monitor multiple online sources to find mining projects, auctions, and tenders, extracting structured data for sales processing.

## 🔍 Data Sources

1.  **PARIVESH Portal**: Extracts Environmental Clearances (EC) for mining projects.
2.  **MSTC Portal**: Monitors e-Auctions and tenders for minerals and coal.
3.  **News APIs**: Fetches recent mining news using NewsAPI or GNews.
4.  **Company Portals**: Scrapes press releases from major firms like **ONGC**, **Oil India**, and **Hindustan Zinc**.

## ⚙️ Features

- **Automated Scraping**: Uses Playwright for dynamic JS-rendered sites (PARIVESH) and BeautifulSoup for static pages.
- **Intelligent Processing**: Filters specifically for mining-related keywords and removes duplicates.
- **Structured Data**: Normalizes all findings into a clean JSON format.
- **Workflow Ready**: Marks all new discoveries as "Pending Approval".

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

3.  **Install Dependencies**:
    ```bash
    pip install playwright beautifulsoup4 requests pydantic
    playwright install chromium
    ```

### Usage

Run the discovery engine:
```bash
python3 discovery_engine.py
```

**Optional: Use NewsAPI**
To include news results, provide your API key:
```bash
python3 discovery_engine.py --news-key YOUR_API_KEY
```

## 📦 Output Format (JSON)

Discovered opportunities are saved in `opportunities.json` in the following format:

```json
{
  "company_name": "Hindustan Zinc",
  "project_name": "Our Mining Operations",
  "location": "India",
  "state": "India",
  "mineral_type": "Minerals",
  "project_type": "Announcement",
  "status": "Pending Approval",
  "date": "2026-03-20",
  "source": "https://www.hzlindia.com/media/press-releases/"
}
```

## 🚨 Control Step
All opportunities are automatically marked as **"Pending Approval"**. No automated sales actions are taken without manual verification in the sales pipeline.

---
*Created for automated mining opportunity discovery and early-stage sales workflows.*
