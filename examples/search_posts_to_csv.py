"""Search Threads posts by keyword and save them to CSV.

The simplest use case: give the scraper one or more keywords, get back every
public post that mentions them, with text, author, date, likes, replies,
reposts and media. No Threads login or Meta app review needed.

Cost of this exact input: about 100 posts = $0.20 on Apify's free plan
($2 per 1,000 posts saved; Apify includes $5 of free usage every month).
`maxItems` is the hard cap on what a run can cost.

Run:
    pip install -r requirements.txt
    export APIFY_TOKEN=your_token   # Apify Console > Settings > API & Integrations
    python examples/search_posts_to_csv.py
"""

import os
import sys

import pandas as pd
from apify_client import ApifyClient

# --- edit these -------------------------------------------------------------
KEYWORDS = ["duolingo", "shopify"]  # brand, product, hashtag or short phrase
DATE_FROM = "24 hours"              # or a date like "2026-11-01"
LANGUAGES = ["en"]                  # filtered posts are not charged; use [] for all
MAX_POSTS_PER_KEYWORD = 50
MAX_ITEMS = 100                     # also the cost cap: 100 posts = $0.20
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
        "languages": LANGUAGES,
        "maxPostsPerQuery": MAX_POSTS_PER_KEYWORD,
        "maxItems": MAX_ITEMS,
    })
    posts = pd.DataFrame(client.dataset(run.default_dataset_id).list_items().items)

    if posts.empty:
        print("No posts found. Try a wider date range or drop the language filter.")
        return

    posts = posts.sort_values(["replyCount", "likeCount"], ascending=False)
    columns = ["searchQuery", "createdAt", "username", "likeCount", "replyCount", "text", "url"]
    posts[columns].to_csv("mentions.csv", index=False)
    print(f"{len(posts)} posts saved to mentions.csv")


if __name__ == "__main__":
    main()
