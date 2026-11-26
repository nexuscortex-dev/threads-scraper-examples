"""Export the replies (comments) of Threads posts to CSV.

Paste the links of one or more posts, get every visible reply back with text,
author, likes, language and `isLikedByAuthor` (whether the post's author liked
that reply). The post itself is the first row of each thread, with its like,
reply, repost and quote counts. No Threads login needed.

Note on coverage: Threads shows logged-out visitors only about 40 direct
replies per post (about 20 top + 20 newest), so busy threads are partial —
the run's status message says when a post was cut short. Posts with fewer
than ~20 replies are usually complete.

Cost: $1 per 1,000 results. The input below (one post, up to 30 replies)
returned 31 rows in 37 seconds on 26 Nov 2026 — about $0.03.
"""

import os
import sys

import pandas as pd
from apify_client import ApifyClient

# --- edit these -------------------------------------------------------------
POST_URLS = [
    "https://www.threads.com/@zuck/post/DfaNgswkQPG",
]
MAX_REPLIES_PER_POST = 30
INCLUDE_NESTED = False   # also collect replies to replies (the conversation tree)
MAX_ITEMS = 100          # hard cost cap: 100 results = $0.10
# ----------------------------------------------------------------------------


def main() -> None:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations)")

    client = ApifyClient(token)
    run = client.actor("nexuscortex/threads-replies-scraper").call(run_input={
        "postUrls": POST_URLS,
        "maxRepliesPerPost": MAX_REPLIES_PER_POST,
        "includeNestedReplies": INCLUDE_NESTED,
        "maxItems": MAX_ITEMS,
    })
    rows = pd.DataFrame(client.dataset(run.default_dataset_id).list_items().items)

    if rows.empty:
        print("No rows returned — check the post links.")
        return

    rows = rows.sort_values(["rootPostUrl", "type", "likeCount"], ascending=[True, True, False])
    columns = [c for c in ["type", "createdAt", "username", "text", "likeCount", "isLikedByAuthor", "url", "rootPostUrl"] if c in rows]
    rows[columns].to_csv("replies.csv", index=False)
    replies = rows[rows["type"] == "reply"]
    print(f"{len(rows)} rows ({len(replies)} replies) saved to replies.csv")


if __name__ == "__main__":
    main()
