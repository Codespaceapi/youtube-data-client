"""YouTubeClient: transcripts, video descriptions and comments in one line each.

It calls the hosted Apify Actors (codespace/youtube-*-scraper). You pay Apify per result;
a free Apify account includes monthly credit. Only the Python standard library is used.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from typing import Any, Callable, Iterable, Optional, Sequence

from .errors import AuthError, OutOfCredit, RateLimited, TranscriptUnavailable, VideoUnavailable, YouTubeClientError
from .models import Comment, Transcript, Video

API_ROOT = "https://api.apify.com/v2/acts"
VIDEOS = "codespace~youtube-scraper"
TRANSCRIPTS = "codespace~youtube-transcript-scraper"
COMMENTS = "codespace~youtube-comments-scraper"
SIGN_UP = "https://console.apify.com/sign-up?utm_source=github&utm_medium=sdk&utm_campaign=youtube-data-client&utm_content=no-key"

Transport = Callable[[str, dict, float, str, float], list]
GetTransport = Callable[[str, str, float], dict]
API_V2 = "https://api.apify.com/v2"


def _http_get(path: str, api_key: str, timeout: float) -> dict:
    """GET one Apify API path (for the free key check). The key goes in a header."""
    request = urllib.request.Request(f"{API_V2}/{path}", headers={"Authorization": f"Bearer {api_key}"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        if error.code in (401, 403):
            raise AuthError("The API key was rejected (HTTP %s). Check your Apify token." % error.code) from error
        raise YouTubeClientError(f"HTTP {error.code}") from error
    except urllib.error.URLError as error:
        raise YouTubeClientError(f"Network error: {error.reason}") from error


def _http_transport(actor: str, run_input: dict, max_cost: float, api_key: str, timeout: float) -> list:
    """Run an Actor and return its result rows in one request. The key goes in a header, never in the URL."""
    request = urllib.request.Request(
        f"{API_ROOT}/{actor}/run-sync-get-dataset-items?maxTotalChargeUsd={max_cost}",
        data=json.dumps(run_input).encode("utf-8"),
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")[:300]
        if error.code in (401, 403):
            raise AuthError("The API key was rejected (HTTP %s). Check your Apify token." % error.code) from error
        if error.code == 402:
            raise OutOfCredit("The Apify account has no credit left (HTTP 402).") from error
        if error.code == 429:
            raise RateLimited("Too many requests (HTTP 429). Try again in a moment.") from error
        raise YouTubeClientError(f"HTTP {error.code}: {body}") from error
    except urllib.error.URLError as error:
        raise YouTubeClientError(f"Network error: {error.reason}") from error


class YouTubeClient:
    """Create it once, call it as often as you like.

        client = YouTubeClient(api_key="YOUR_APIFY_TOKEN")
        video = client.get_video("https://www.youtube.com/watch?v=VIDEO_ID")
        print(video.description)

    api_key: your Apify API token. If left out, the APIFY_TOKEN environment variable is used.
    max_cost_usd: spending limit per call in US dollars. The run stops before it goes over.
    retries: how often to try again when YouTube blocked a request (blocked results are free).
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        max_cost_usd: float = 0.5,
        timeout: float = 600,
        retries: int = 2,
        transport: Optional[Transport] = None,
        get_transport: Optional[GetTransport] = None,
    ):
        self.api_key = (api_key or os.environ.get("APIFY_TOKEN") or "").strip()
        if not self.api_key and transport is None:
            raise AuthError(
                "No API key. Pass api_key=... or set the APIFY_TOKEN environment variable.\n"
                f"No account yet? A free one includes monthly credit: {SIGN_UP}\n"
                "Your token: https://console.apify.com/settings/integrations"
            )
        self.max_cost_usd = max_cost_usd
        self.timeout = timeout
        self.retries = retries
        self._transport = transport or _http_transport
        self._get = get_transport or _http_get

    # ---------- key check (free) ----------

    def check(self) -> dict:
        """Check that the key works. Free: it starts no run and costs nothing.

        Returns {"ok": True, "username": ..., "plan": ..., "monthly_usage_usd": ..., "monthly_limit_usd": ...}.
        Fields Apify does not return are None. Raises AuthError when the key is wrong.
        """
        me = (self._get("users/me", self.api_key, self.timeout) or {}).get("data", {})
        try:
            limits = (self._get("users/me/limits", self.api_key, self.timeout) or {}).get("data", {})
        except YouTubeClientError:
            limits = {}
        return {
            "ok": True,
            "username": me.get("username"),
            "plan": (me.get("plan") or {}).get("id") if isinstance(me.get("plan"), dict) else me.get("plan"),
            "monthly_usage_usd": (limits.get("current") or {}).get("monthlyUsageUsd"),
            "monthly_limit_usd": (limits.get("limits") or {}).get("maxMonthlyUsageUsd"),
        }

    # ---------- internal ----------

    def _run(self, actor: str, run_input: dict, max_cost: Optional[float]) -> list[dict]:
        limit = self.max_cost_usd if max_cost is None else max_cost
        attempt = 0
        while True:
            rows = self._transport(actor, run_input, limit, self.api_key, self.timeout)
            blocked = [r for r in rows if r.get("retryable")]
            if not rows or len(blocked) < len(rows) or attempt >= self.retries:
                return rows
            attempt += 1
            time.sleep(2 * attempt)

    @staticmethod
    def _error_of(row: dict) -> Optional[str]:
        if row.get("retryable"):
            return "blocked by YouTube after all retries (free; try again later)"
        if row.get("error"):
            return f"{row['error']} {row.get('note', '')}".strip()
        return None

    # ---------- videos and descriptions ----------

    def get_videos(self, urls: Iterable[str] | str, limit: int = 10, *, since: Optional[str] = None, max_cost_usd: Optional[float] = None) -> list[Video]:
        """Videos from video, Shorts, channel or playlist links, with description, links, views and channel.

        limit: how many videos in total. since: only newer videos, for example "30 days".
        Costs about $0.003 per video on the Apify Starter plan.
        """
        urls = [urls] if isinstance(urls, str) else list(urls)
        run_input: dict[str, Any] = {"startUrls": [{"url": u} for u in urls], "maxResults": limit}
        if since:
            run_input["oldestPostDate"] = since
        rows = self._run(VIDEOS, run_input, max_cost_usd)
        return [Video.from_row(r) for r in rows if not self._error_of(r)]

    def get_video(self, url: str, *, max_cost_usd: Optional[float] = None) -> Video:
        """One video. Raises VideoUnavailable if it can't be read."""
        rows = self._run(VIDEOS, {"startUrls": [{"url": url}], "maxResults": 1}, max_cost_usd)
        for row in rows:
            problem = self._error_of(row)
            if problem:
                raise VideoUnavailable(url, problem)
            return Video.from_row(row)
        raise VideoUnavailable(url, "no result")

    def get_description(self, url: str, **kwargs: Any) -> str:
        """Just the description text of one video."""
        return self.get_video(url, **kwargs).description

    # ---------- transcripts ----------

    def get_transcripts(
        self,
        urls: Iterable[str] | str,
        languages: Sequence[str] = ("en",),
        *,
        limit_per_source: int = 10,
        include_srt: bool = False,
        max_cost_usd: Optional[float] = None,
    ) -> list[Transcript]:
        """Transcripts for videos, channels or playlists. Every result has `.ok` and `.status`.

        Videos without captions are returned with ok=False and are free. Costs about $0.0025 per transcript.
        """
        urls = [urls] if isinstance(urls, str) else list(urls)
        run_input: dict[str, Any] = {"urls": urls, "languages": list(languages), "maxVideosPerSource": limit_per_source}
        if include_srt:
            run_input["includeSrt"] = True
        rows = self._run(TRANSCRIPTS, run_input, max_cost_usd)
        return [Transcript.from_row(r) for r in rows]

    def get_transcript(self, url: str, languages: Sequence[str] = ("en",), *, include_srt: bool = False, max_cost_usd: Optional[float] = None) -> Transcript:
        """The transcript of one video. Raises TranscriptUnavailable when there is none."""
        results = self.get_transcripts([url], languages, limit_per_source=1, include_srt=include_srt, max_cost_usd=max_cost_usd)
        if not results:
            raise TranscriptUnavailable(url, "no_result")
        result = results[0]
        if not result.ok:
            raise TranscriptUnavailable(url, result.status, result.raw.get("note", ""))
        return result

    # ---------- comments ----------

    def get_comments(self, url: str, limit: int = 100, *, replies: bool = False, sort: str = "TOP_COMMENTS", max_cost_usd: Optional[float] = None) -> list[Comment]:
        """Comments of one video. sort is TOP_COMMENTS or NEWEST_FIRST. Costs about $0.0015 per comment."""
        run_input: dict[str, Any] = {"startUrls": [{"url": url}], "maxComments": limit, "sortCommentsBy": sort, "includeReplies": replies}
        cost = max_cost_usd if max_cost_usd is not None else max(self.max_cost_usd, limit * 0.003)
        rows = self._run(COMMENTS, run_input, cost)
        return [Comment.from_row(r) for r in rows if not self._error_of(r) and r.get("type") in (None, "comment", "reply")]
