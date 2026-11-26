"""Find people on Threads who are asking for the service you sell.

People post "looking for a photographer", "need a web designer" or "can anyone
recommend a plumber" on Threads every day. The onlyRequests filter keeps the
posts where someone is ASKING and drops sellers advertising the same service
(in English, Ukrainian, Russian, Spanish, Portuguese, Indonesian and Malay).
When a seller replies to a request, you get the original request instead.
Filtered posts are not charged.

With a monitor name, each run returns only new requests, so you can run it
every morning and read a fresh lead list. The measured input below returned
36 leads in 14 seconds (26 Nov 2026); a daily run saving ~20 posts costs
about $1.20 a month.

Read each post before replying: the filter is a phrase check, not a person,
and it occasionally keeps jokes or sellers phrased as questions.
"""

import os
import sys

import pandas as pd
from apify_client import ApifyClient

# --- edit these: use the words your buyers write, not your own job title ----
SEARCH_QUERIES = [
    "looking for a photographer",
    "need a photographer",
]
MONITOR_NAME = "photographer-leads"  # runs with the same name return only new posts
MAX_ITEMS = 50                       # hard cost cap: 50 posts = $0.10
# ----------------------------------------------------------------------------


def main() -> None:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations)")

    client = ApifyClient(token)
    run = client.actor("nexuscortex/threads-search-scraper").call(run_input={
        "searchQueries": SEARCH_QUERIES,
        "onlyRequests": True,
        "dateFrom": "24 hours",
        "monitorName": MONITOR_NAME,
        "maxPostsPerQuery": 25,
        "maxItems": MAX_ITEMS,
    })
    leads = pd.DataFrame(client.dataset(run.default_dataset_id).list_items().items)

    if leads.empty:
        print("No new requests today.")
        return

    leads = leads.sort_values("createdAt", ascending=False)
    columns = ["createdAt", "username", "text", "url", "requestSignal"]
    leads[columns].to_csv("leads.csv", index=False)
    print(f"{len(leads)} new requests saved to leads.csv — read each post before replying.")


if __name__ == "__main__":
    main()
