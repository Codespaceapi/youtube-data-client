"""Print the most liked comments of a video.

Usage: python top_comments.py https://www.youtube.com/watch?v=8jPQjjsBbIc 20
Cost:  about $0.0015 per comment.
"""
import sys

from youtube_data_client import YouTubeClient

url = sys.argv[1] if len(sys.argv) > 1 else "https://www.youtube.com/watch?v=8jPQjjsBbIc"
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20

for c in YouTubeClient().get_comments(url, limit=limit):
    print(f"{c.likes:>6}  {c.author}: {c.text[:120]}")
