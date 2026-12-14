"""youtube-data-client: transcripts, video descriptions and comments in one line each.

Unofficial. Not affiliated with YouTube or Google.
"""
from .client import YouTubeClient
from .errors import AuthError, OutOfCredit, RateLimited, TranscriptUnavailable, VideoUnavailable, YouTubeClientError
from .models import Comment, Segment, Transcript, Video

__version__ = "0.1.0"
__all__ = [
    "YouTubeClient", "Video", "Transcript", "Segment", "Comment",
    "YouTubeClientError", "AuthError", "OutOfCredit", "RateLimited", "TranscriptUnavailable", "VideoUnavailable",
]
