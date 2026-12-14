"""python -m youtube_data_client check   (free: checks that your key works)"""
from __future__ import annotations

import sys

from .client import YouTubeClient
from .errors import YouTubeClientError


def main(argv: list[str]) -> int:
    if argv[:1] != ["check"]:
        print("Usage: python -m youtube_data_client check\nChecks that your APIFY_TOKEN works. Free: it costs nothing.")
        return 2
    try:
        info = YouTubeClient().check()
    except YouTubeClientError as error:
        print(f"Key check failed: {error}")
        return 1
    print(f"Key works. Account: {info['username']}  Plan: {info['plan']}")
    if info["monthly_usage_usd"] is not None and info["monthly_limit_usd"] is not None:
        print(f"Used this month: ${info['monthly_usage_usd']} of ${info['monthly_limit_usd']} limit")
    print("You are ready. Next: run examples/quickstart.py")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
