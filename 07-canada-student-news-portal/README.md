# Canada Academic & IRCC International Student News Portal
[![View Live News Portal](https://img.shields.io/badge/View_Live_News_Portal-GitHub_Pages-0f2342?style=for-the-badge&logo=github&logoColor=white)](https://mohittanvar57-cloud.github.io/data-science-portfolio/07-canada-student-news-portal/)

An automated, zero-cost editorial news aggregator tracking **Canadian university admissions, IRCC study permit allocations, PAL/TAL updates, and Post-Graduation Work Permit (PGWP)** announcements across multiple verified sources—complete with source banners, category filtering, and scheduled CI/CD updates.

## How the Auto-Update Pipeline Works
1. **Python ETL Scraper (`fetch_news.py`):** Queries official Government of Canada / IRCC feeds, CIC News, University Affairs Canada, and higher-education RSS endpoints using Python's standard library (`urllib.request` + `xml.etree.ElementTree`), deduplicating stories and attaching publication banners.
2. **GitHub Actions Cron Scheduler (`.github/workflows/update-news.yml`):** Executes `fetch_news.py` every **6 hours** and automatically commits fresh `news_data.json` back to `main`.
3. **Formal Editorial Frontend (`index.html`):** Hosted on **GitHub Pages**, rendering a live featured hero story, source badges, keyword search, and category tabs.
