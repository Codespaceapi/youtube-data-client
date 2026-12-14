# youtube-data-client

**Transcripts, video descriptions and comments from YouTube, in one line each. No YouTube API key, no quota.**

```python
from youtube_data_client import YouTubeClient

client = YouTubeClient(api_key="YOUR_APIFY_TOKEN")

transcript = client.get_transcript("https://www.youtube.com/watch?v=VIDEO_ID")
print(transcript.text)
```

> **Who made this:** I'm Finn. This client calls the hosted YouTube Actors that I also run on [Apify](https://apify.com/codespace?utm_source=github&utm_medium=readme&utm_campaign=youtube-data-client&utm_content=top), so **the costs below are for our own product**. The client is free and MIT licensed. Unofficial, not affiliated with YouTube or Google, and not related to the `youtube-transcript-api` package.

## Install

```bash
pip install git+https://github.com/Codespaceapi/youtube-data-client
```

Python 3.9 or newer. No other packages.

## Get a key (2 minutes)

The "API key" is an Apify token. A free Apify account includes monthly credit, enough to try everything here: [sign up](https://console.apify.com/sign-up?utm_source=github&utm_medium=readme&utm_campaign=youtube-data-client&utm_content=signup), then copy your token from *Settings > Integrations*. Pass it as `api_key=...` or set the `APIFY_TOKEN` environment variable. Never put it in code you publish.

Then check that it works. This is free, it starts no run:

```bash
python -m youtube_data_client check
```

```text
Key works. Account: yourname  Plan: FREE
Used this month: $0.4 of $5 limit
```

The free plan gives $5 of credit each month and needs no credit card. That is roughly 1,800 transcripts at the free-plan price. You pay Apify only if you go beyond it.

## What you can do

```python
client = YouTubeClient()   # uses APIFY_TOKEN

# One video: description, links in it, views, likes, channel
video = client.get_video("https://www.youtube.com/watch?v=VIDEO_ID")
print(video.title, video.views)
print(video.description)
print(video.links)          # every link from the description

# The latest videos of a channel or playlist
for v in client.get_videos("https://www.youtube.com/@TED", limit=10, since="30 days"):
    print(v.published, v.title)

# Transcripts: one video, or many
t = client.get_transcript("https://youtu.be/VIDEO_ID", languages=["en", "de"], include_srt=True)
for seg in t.segments:
    print(seg.start, seg.text)

results = client.get_transcripts(["https://youtu.be/AAA", "https://youtu.be/BBB"])
good = [r for r in results if r.ok]       # videos without captions come back with ok=False

# Comments
for c in client.get_comments("https://youtu.be/VIDEO_ID", limit=50):
    print(c.likes, c.author, c.text)
```

| Method | Returns | About what it costs* |
|---|---|---|
| `get_video(url)`, `get_description(url)` | `Video` / `str` | $0.003 per video |
| `get_videos(urls, limit, since)` | `list[Video]` | $0.003 per video |
| `get_transcript(url, languages, include_srt)` | `Transcript` (raises `TranscriptUnavailable`) | $0.0025 per transcript |
| `get_transcripts(urls, ...)` | `list[Transcript]`, each with `.ok` and `.status` | $0.0025 per transcript; videos without captions are free |
| `get_comments(url, limit, replies, sort)` | `list[Comment]` | $0.0015 per comment |
| `check()` | account info, free | $0 |

\*On the Apify Starter plan. Prices can change, so check the Actor pages: [videos](https://apify.com/codespace/youtube-scraper?utm_source=github&utm_medium=readme&utm_campaign=youtube-data-client&utm_content=videos), [transcripts](https://apify.com/codespace/youtube-transcript-scraper?utm_source=github&utm_medium=readme&utm_campaign=youtube-data-client&utm_content=transcripts), [comments](https://apify.com/codespace/youtube-comments-scraper?utm_source=github&utm_medium=readme&utm_campaign=youtube-data-client&utm_content=comments).

Every result has `.raw`, the untouched row from the API, with more fields than the short names above.

## Safe by default

- **Spending limit.** Each call is capped at `max_cost_usd` (default 0.5 USD; comments scale with `limit`). The run stops before it goes over. Change it per client or per call: `YouTubeClient(max_cost_usd=2)` or `get_comments(..., max_cost_usd=1)`.
- **Retries.** When YouTube blocks a request, the client waits and tries again (`retries=2`). Blocked results are free.
- **Clear errors.** `AuthError` (bad key), `OutOfCredit`, `RateLimited`, `TranscriptUnavailable` (with `.status` such as `no_captions`), `VideoUnavailable`. All inherit from `YouTubeClientError`.
- **Key stays in a header**, never in a URL, and is not printed or logged.

## Limits

- Needs an Apify account, because the data comes from hosted Actors. If you prefer to run everything yourself, look at `yt-dlp` and similar tools.
- A call waits until the run finishes (up to `timeout`, default 10 minutes). For very large jobs, use Apify's own client and run asynchronously. See [youtube-scraper-examples](https://github.com/Codespaceapi/youtube-scraper-examples).
- Only public data. Respect YouTube's terms, copyright and creators.
- Early version (0.1.0). It is covered by offline tests with a fake transport. If a live call misbehaves, please open an issue with the method and the error, without your key.

## More from the same author

- [youtube-scraper-examples](https://github.com/Codespaceapi/youtube-scraper-examples): Python, Node.js and curl examples
- [youtube-transcript-action](https://github.com/Codespaceapi/youtube-transcript-action): a GitHub Action for transcripts
- [youtube-data-skills](https://github.com/Codespaceapi/youtube-data-skills): agent skills for YouTube research

## Develop

```bash
python -m unittest discover -s tests -v
```

Pull requests welcome. MIT licensed.
