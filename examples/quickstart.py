"""The shortest way in. Set APIFY_TOKEN first (or pass api_key=...).  Cost: about 1 cent."""
from youtube_data_client import YouTubeClient

client = YouTubeClient()  # reads APIFY_TOKEN

video = client.get_video("https://www.youtube.com/watch?v=8jPQjjsBbIc")
print(video.title, "|", video.views, "views")
print(video.description[:300])
print("Links in the description:", video.links)

transcript = client.get_transcript("https://www.youtube.com/watch?v=8jPQjjsBbIc")
print(transcript.text[:300])
