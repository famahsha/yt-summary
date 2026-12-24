"""The fallback chain: try each transcript source in order."""
from subtitles import get_youtube_captions
from gemini_transcript import get_gemini_transcript
from supadata_transcript import get_supadata_transcript     # NEW
from errors import VideoNotAccessible, NoSpeech

SOURCES = [
    get_youtube_captions,      # Way 1: YouTube subtitles
    get_gemini_transcript,     # Way 2: Gemini watches the video
    get_supadata_transcript,   # Way 3: Supadata (third-party)  NEW
]

def get_transcript(video_id):
    """Try each source. If one fails, automatically try the next."""
    log = []   # remembers what happened, to show later
    for source in SOURCES:
        try:
            result = source(video_id)
            log.append(f"{source.__name__}: OK")
            result["log"] = log
            return result
        except (VideoNotAccessible, NoSpeech):
            raise            # stop immediately: no backup can fix these
        except Exception as e:
            log.append(f"{source.__name__}: failed ({e})")
    # Every source failed: clear error, no fake transcript
    raise Exception("No transcript could be obtained. " + " | ".join(log))