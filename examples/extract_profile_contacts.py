"""Find Threads accounts in a niche, with the contact details they publish.

Searches Threads profiles by keyword and returns each account's follower
count, bio and bio links. With extractContacts on, profile rows also include
the emails and phone numbers the account owner published in their OWN public
bio. Nothing is read from post text or logged-in pages.

Useful for building a list of creators or businesses in a niche. In a
25 Nov 2026 test, "wedding photographer" returned 97 accounts; of a 50-profile
sample, 2 had a public email and 13 a public phone number. Most accounts
publish neither, so treat contacts as a bonus, not a guarantee.

LEGAL: these details are personal data even though they are public. Use them
only where you have a lawful basis under privacy laws such as GDPR or CCPA,
follow Meta's terms, and never use them for unsolicited bulk messages.
"""

import os
import sys

import pandas as pd
from apify_client import ApifyClient

# --- edit these -------------------------------------------------------------
KEYWORDS = ["wedding photographer"]  # the niche you are looking for
MAX_PROFILES_PER_KEYWORD = 50        # up to 100
MAX_ITEMS = 50                       # hard cost cap: 50 profiles = $0.10
# ----------------------------------------------------------------------------


def main() -> None:
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        sys.exit("Set APIFY_TOKEN first (Apify Console > Settings > API & Integrations)")

    client = ApifyClient(token)
    run = client.actor("nexuscortex/threads-search-scraper").call(run_input={
        "searchQueries": KEYWORDS,
        "searchProfiles": True,
        "maxProfilesPerQuery": MAX_PROFILES_PER_KEYWORD,
        "extractContacts": True,
        "maxPostsPerQuery": 1,    # the minimum; this example is about profiles
        "maxItems": MAX_ITEMS,
    })
    rows = pd.DataFrame(client.dataset(run.default_dataset_id).list_items().items)
    profiles = rows[rows["type"] == "profile"] if not rows.empty else rows

    if profiles.empty:
        print("No profiles found.")
        return

    def has_contact(row: pd.Series) -> bool:
        return any(isinstance(row.get(c), list) and row.get(c) for c in ("emails", "phones"))

    with_contact = profiles.apply(has_contact, axis=1).sum() if len(profiles) else 0
    for col in ("emails", "phones"):
        if col in profiles:
            profiles[col] = profiles[col].apply(lambda v: ", ".join(v) if isinstance(v, list) else v)
    columns = [c for c in ["username", "fullName", "followerCount", "biography", "emails", "phones", "url"] if c in profiles]
    profiles.sort_values("followerCount", ascending=False)[columns].to_csv("profiles.csv", index=False)
    print(f"{len(profiles)} profiles saved to profiles.csv ({with_contact} with a public email or phone)")


if __name__ == "__main__":
    main()
