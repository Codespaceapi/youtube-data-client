"""Errors raised by the client. All inherit from YouTubeClientError."""
from __future__ import annotations


class YouTubeClientError(Exception):
    """Base class for every error of this package."""


class AuthError(YouTubeClientError):
    """The API key is missing or was rejected."""


class OutOfCredit(YouTubeClientError):
    """The Apify account has no credit left (HTTP 402)."""


class RateLimited(YouTubeClientError):
    """Too many requests (HTTP 429)."""


class TranscriptUnavailable(YouTubeClientError):
    """The video has no transcript. `status` says why: no_captions, video_unavailable, age_restricted, ..."""

    def __init__(self, url: str, status: str, note: str = ""):
        super().__init__(f"No transcript for {url}: {status}. {note}".strip())
        self.url, self.status, self.note = url, status, note


class VideoUnavailable(YouTubeClientError):
    """The video could not be read (private, removed, blocked after all retries)."""

    def __init__(self, url: str, reason: str = ""):
        super().__init__(f"Could not read {url}: {reason}".strip())
        self.url, self.reason = url, reason
