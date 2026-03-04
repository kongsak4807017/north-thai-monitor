---
name: thailand-intel-center-manager
description: Managing the Thailand Intelligence Monitor system. Covers data crawling, social pulse analysis, live cam integration, and dynamic DB-driven settings. Use when maintaining or expanding the situation awareness dashboard.
---

# Thailand Intelligence Center Manager Skill

This skill provides expert procedures for maintaining the Thailand Intelligence Monitor (Inspired by World Monitor).

## Core Responsibilities

### 1. Data Ingestion Orchesration
- **RSS/News:** Ensure crawlers use the database `sources` table.
- **Scraping:** Use `lxml` and ignore character encoding warnings for Thai sites.
- **Trigger:** Use `/crawl/trigger` POST after updating settings.

### 2. Social Media Surveillance
- **Watchlist:** Manage Facebook pages via the `watchlist` tab in Settings.
- **Graph API:** Always verify Page IDs before adding to the registry.
- **Thresholds:** Adjust `min_share_threshold` to filter noise.

### 3. Visual Intelligence (Map & HUD)
- **Live Cams:** Use YouTube Embeds for stable streams. Add new locations via the `manage_cams` API.
- **Layers:** Maintain News, Social, and Cam layers independently to prevent marker disappearing.

## Project Shortcuts
- **Backend:** FastAPI in `backend/app/`
- **Frontend:** Vanilla JS/CSS in `frontend/`
- **DB:** SQLite `north_thai_monitor.db` (Table: `sources`, `watchlist_pages`, `webcams`)

## Troubleshooting
- **Missing Markers:** Check `latitude` and `longitude` fields in DB.
- **Empty Social Pulse:** Check `watchlist_pages` activity and `min_share_threshold` values.
- **500 Error:** Check for DB schema mismatches (e.g., missing `category` column).
