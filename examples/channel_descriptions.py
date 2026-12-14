"""Print the links from the descriptions of a channel's latest videos.

Usage: python channel_descriptions.py https://www.youtube.com/@TED 10
Cost:  about $0.003 per video.
"""
import sys

from youtube_data_client import YouTubeClient

channel = sys.argv[1] if len(sys.argv) > 1 else "https://www.youtube.com/@TED"
limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5

for video in YouTubeClient().get_videos(channel, limit=limit):
    print(f"\n{video.title}")
    for link in video.links:
        print("  ", link)
