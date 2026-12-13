"""Check the restored snapshot before a scheduled weekend refresh."""

import json
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


def scheduled_delay(now, last_refresh):
    # The Saturday trigger can arrive on Sunday, and Sunday's on Monday.
    saturday = now - timedelta(days=(now.weekday() - 5) % 7)
    weekend_start = saturday.replace(hour=22, minute=0, second=0, microsecond=0)
    if last_refresh and last_refresh >= weekend_start:
        return None
    opening = now.replace(hour=22, minute=0, second=0, microsecond=0)
    if now.weekday() in (5, 6) and 19 <= now.hour < 22:
        return (opening - now).total_seconds()
    # The workflow checks the actual time again immediately before scraping.
    return 0


if __name__ == "__main__":
    last = json.loads(Path("snapshot.json").read_text()).get("lastSuccessfulRefresh")
    delay = scheduled_delay(datetime.now(timezone.utc), datetime.fromisoformat(last) if last else None)
    if delay is None:
        print("Already refreshed this weekend. Skipping refresh and publication.")
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print("skip=true", file=output)
    elif delay:
        print(f"Waiting {delay:.0f}s for the 22:00 UTC opening", flush=True)
        time.sleep(delay)
