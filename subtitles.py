"""Tools for YouTube: video ID, subtitles, time format."""
from youtube_transcript_api import (YouTubeTranscriptApi, VideoUnavailable,
                                    VideoUnplayable, AgeRestricted, InvalidVideoId)
from errors import VideoNotAccessible
from youtube_transcript_api import (YouTubeTranscriptApi, VideoUnavailable,
                                    VideoUnplayable, AgeRestricted, InvalidVideoId,
                                    TranscriptsDisabled)

def format_time(seconds):
    """Turn seconds into minutes:seconds, e.g. 75 -> 1:15"""
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def get_video_id(link):
    """Extract the 11-character video ID from any YouTube link."""
    link = link.strip()
    if "youtu.be/" in link:
        return link.split("youtu.be/")[1][:11]     # short link
    if "/shorts/" in link:
        return link.split("/shorts/")[1][:11]      # Shorts link
    if "v=" in link:
        return link.split("v=")[1][:11]            # normal link
    raise Exception("Invalid YouTube link")


def get_youtube_captions(video_id):
    """Get subtitles in the spoken language, returned in our standard shape."""
    try:
        available = list(YouTubeTranscriptApi().list(video_id))
    except VideoUnplayable as e:           # e.g. private video (YouTube gives the reason)
        raise VideoNotAccessible(f"This video is not accessible: {e.reason}")
    except (VideoUnavailable, InvalidVideoId):
        raise VideoNotAccessible("This video is unavailable (removed or doesn't exist).")
    except AgeRestricted:
        raise VideoNotAccessible("This video is age-restricted.")
    except TranscriptsDisabled:            # NEW: video is fine, but has no subtitles
        raise Exception("subtitles are disabled for this video")
    auto = [t for t in available if t.is_generated]       # made by YouTube
    manual = [t for t in available if not t.is_generated] # made by humans

    # Choose the best subtitles
    if auto:
        spoken = auto[0].language_code[:2]
        same_lang_manual = [t for t in manual if t.language_code[:2] == spoken]
        chosen = same_lang_manual[0] if same_lang_manual else auto[0]
    elif manual:
        chosen = manual[0]
    else:
        raise Exception("no subtitles")

    fetched = chosen.fetch()

    # Return the STANDARD shape
    return {
        "source": "YouTube captions (auto-generated)" if chosen.is_generated
                  else "YouTube captions (human-made)",
        "language": fetched.language_code[:2],
        "lines": [{"start": l.start, "text": l.text} for l in fetched],
    }