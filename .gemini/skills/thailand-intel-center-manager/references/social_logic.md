# Social Pulse & AI Analysis

## Facebook Intelligence
Target: `mbasic.facebook.com` or `facebook.com/plugins/page.php`.

### AI Process:
1.  **Ranking:** Interaction Weight = `(Likes * 1) + (Shares * 5)`.
2.  **Filtering:** Only keep posts with specific keywords (Urgent, Disaster, Arrest).
3.  **Summarization:** Truncate content and prepend AI status tags (🔥 TRENDING, 🚨 URGENT).

### Watchlist Registry:
All monitored pages must exist in `watchlist_pages` table with a defined `min_share_threshold`.
