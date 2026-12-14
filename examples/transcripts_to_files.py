"""Save the transcripts of several videos as text files. Videos without captions are skipped (and free).

Usage: python transcripts_to_files.py URL [URL ...]
Cost:  about $0.0025 per transcript.
"""
import re
import sys
from pathlib import Path

from youtube_data_client import YouTubeClient

urls = sys.argv[1:] or ["https://www.youtube.com/watch?v=8jPQjjsBbIc"]
out = Path("transcripts")
out.mkdir(exist_ok=True)

for t in YouTubeClient().get_transcripts(urls):
    if not t.ok:
        print("skipped:", t.url, t.status)
        continue
    name = re.sub(r"[^A-Za-z0-9_-]", "_", t.video_id)
    (out / f"{name}.txt").write_text(f"{t.title}\n{t.url}\n\n{t.text}\n", encoding="utf-8")
    print("saved", name, f"({t.word_count} words)")
