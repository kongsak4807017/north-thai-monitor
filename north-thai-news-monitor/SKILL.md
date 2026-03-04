---
name: north-thai-news-monitor
description: Managing news sources, keywords, and crawling logic for the North Thai Monitor project. Use when you need to add/update news sources, modify categorization rules, or debug the news aggregation pipeline.
---

# North Thai News Monitor Skill

This skill provides specialized knowledge and workflows for the North Thai Monitor project's news aggregation system. It is designed to help maintain, expand, and debug the news gathering pipeline, specifically focusing on the Northern Thailand region.

Inspired by the global intelligence dashboard [World Monitor](https://github.com/koala73/worldmonitor), this project uses a similar multi-source approach, although it is tailored for regional use cases.

## Core Workflows

### 1. Managing News Sources

To add or update news sources, follow the structure in `data/sources.json`. This file controls which RSS feeds, Facebook pages, and YouTube channels are monitored.

- **Check source validity**: Use `scripts/test_source.py <RSS_URL>` to verify an RSS feed before adding it.
- **Reference**: See [sources_guide.md](references/sources_guide.md) for a detailed configuration guide.

### 2. Tuning Categorization & Keywords

If news items are being miscategorized, you need to adjust the keyword logic.

- **Keywords**: Defined in the `keywords` object within `data/sources.json`.
- **Logic**: Implemented in `backend/app/services/rss_crawler.py` and `social_monitor.py`.
- **Reference**: See [keyword_logic.md](references/keyword_logic.md) for current rules.

### 3. Debugging the Crawler

If the crawler fails to find news:
1.  **Validate sources**: Run `backend/app/services/source_validator.py` to get a health report.
2.  **Check logs**: Look at `logs/app.log` for crawl-time errors.
3.  **Inspect database**: Query `backend/app/database.py` or use the API to see what's being stored.

## Project Structure

- `backend/app/services/rss_crawler.py`: Core RSS scraping logic.
- `backend/app/services/social_monitor.py`: Social media monitoring.
- `backend/app/services/source_validator.py`: Source health checker.
- `data/sources.json`: Source and keyword configuration.
- `backend/app/routers/news.py`: API endpoints for news retrieval.

## Advanced: Comparing with World Monitor

While North Thai Monitor is focused on regional news (Northern Thailand), `worldmonitor` provides a more advanced architecture:
- **Multi-level AI**: Uses Ollama (local) and various cloud providers for summaries.
- **Hybrid Categorization**: Combines keyword matching with ML and LLM classifiers.
- **Multi-lingual**: Built-in translation for 16 languages.

Consider adapting the "Hybrid Categorization" pattern if keyword-based matching is not sufficient for this project.
