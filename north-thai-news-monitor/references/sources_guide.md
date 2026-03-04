# News Sources Management Guide

This guide explains how to manage news sources in the North Thai Monitor project.

## Sources Configuration (`data/sources.json`)

The primary configuration file for all news sources is `data/sources.json`. It contains regional and national sources for RSS feeds, websites, and social media platforms.

### Structure

```json
{
  "last_updated": "YYYY-MM-DD",
  "description": "...",
  "sources": {
    "PROVINCE_NAME": {
      "facebook_pages": [
        {
          "name": "...",
          "url": "...",
          "page_id": "...",
          "followers": "...",
          "description": "...",
          "priority": "high|medium|low"
        }
      ],
      "youtube_channels": [...],
      "websites": [
        {
          "name": "...",
          "url": "...",
          "rss_feed": "...",
          "description": "...",
          "priority": "..."
        }
      ]
    },
    ...
  },
  "keywords": {
    "provinces": ["...", "..."],
    "disaster": ["...", "..."],
    "health": ["...", "..."],
    ...
  }
}
```

### Adding a New Source

1.  **Identify the province**: Find the appropriate province key in the `sources` object.
2.  **Choose the type**: Add to `facebook_pages`, `youtube_channels`, or `websites`.
3.  **Provide required fields**:
    -   `name`: Display name of the source.
    -   `url`: Main URL of the source.
    -   `rss_feed` (for websites): If available, add the RSS feed URL.
    -   `page_id` / `channel_id`: Identifier for social media services.
4.  **Set Priority**: Use `high` for major news outlets, `medium` for local radio/PR, and `low` for niche sources.

## National Sources

National sources that cover multiple provinces are listed under `national_sources` (if present) or shared via `shared_sources` within a province.

## Verifying Sources

Before adding a source, verify that:
1.  The URL is active and reachable.
2.  The RSS feed (if provided) is valid XML and contains recent items.
3.  Social media IDs are correct.

Use the `scripts/test_source.py` tool to verify an RSS feed before adding it.
