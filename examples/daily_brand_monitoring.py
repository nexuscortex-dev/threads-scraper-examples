"""Get only the NEW Threads posts mentioning your brand, every day.

Same keyword search as search_posts_to_csv.py, plus a monitoring name: the
scraper remembers what earlier runs with the same name already delivered and
returns only new posts. Skipped posts are not charged, so a daily run costs
only what is actually new (typically $0.02-0.10 per day for a brand keyword,
well inside Apify's free $5 monthly usage).

Run it every morning with cron:

    0 8 * * *  cd /path/to/threads-scraper-examples && APIFY_TOKEN=your_token python examples/daily_brand_monitoring.py

or save the input as a task in Apify Console and use Apify's Schedules and
integrations (Google Sheets, Slack, email) instead of this script.
"""

import csv
import os
import sys
from pathlib import Path

import pandas as pd
from apify_client import ApifyClient

# --- edit these -------------------------------------------------------------
KEYWORDS = ["notion"]               # your brand, product or competitor
MONITOR_NAME = "brand-mentions"     # runs with the same name share the "seen" memory
DATE_FROM = "24 hours"
MAX_ITEMS = 200                     # hard cost cap: 200 posts = $0.40
OUT_FILE = Path("mentions-log.csv") # new posts are APPENDED to this file
# ----------------------------------------------------------------------------


def main() -> None:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations)")

    client = ApifyClient(token)
    run = client.actor("nexuscortex/threads-search-scraper").call(run_input={
        "searchQueries": KEYWORDS,
        "sort": "recent",
        "dateFrom": DATE_FROM,
        "monitorName": MONITOR_NAME,
        "maxItems": MAX_ITEMS,
    })
    posts = pd.DataFrame(client.dataset(run.default_dataset_id).list_items().items)

    if posts.empty:
        print("No new mentions since the last run.")
        return

    columns = ["createdAt", "username", "likeCount", "replyCount", "text", "url"]
    write_header = not OUT_FILE.exists()
    posts.sort_values("createdAt")[columns].to_csv(
        OUT_FILE, mode="a", index=False, header=write_header, quoting=csv.QUOTE_MINIMAL,
    )
    print(f"{len(posts)} new mentions appended to {OUT_FILE}")


if __name__ == "__main__":
    main()
