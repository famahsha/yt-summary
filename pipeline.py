"""The whole workflow in ONE function. Used by main.py (Terminal) and app.py (Streamlit)."""
import time
from subtitles import get_video_id, format_time
from transcript import get_transcript
from translate import translate
from summary import summarize
from gemini_client import USAGE, estimated_cost, LANG_NAMES
from errors import NoSpeech
from cache import load_result, save_result


def process_video(link, target):
    """Link + output language -> full result (dictionary). Raises clear errors if something is wrong."""
    start_time = time.time()
    USAGE["input_tokens"] = 0          # reset the token counter for THIS run
    USAGE["output_tokens"] = 0

    if target not in LANG_NAMES:
        raise ValueError("Output language must be 'en' or 'ar'.")

    video_id = get_video_id(link)

    # 1. Cache: done before? -> return it instantly
    saved = load_result(video_id, target)
    if saved:
        saved["from_cache"] = True
        saved["processing_seconds"] = round(time.time() - start_time, 2)
        saved["estimated_cost_usd"] = 0.0
        return saved

    # 2. Transcript (tries all sources automatically)
    data = get_transcript(video_id)
    words = " ".join(l["text"] for l in data["lines"]).replace("[Music]", "").split()
    if len(words) < 20:
        raise NoSpeech("This video has no speech, so no summary was created.")

    lines = [f"[{format_time(l['start'])}] {l['text']}" for l in data["lines"]]
    transcript_text = "\n".join(lines)

    # 3. Translation (only if needed)
    if data["language"] == target:
        translation, note = None, "No translation needed: the video is already in this language."
    else:
        translation = translate(transcript_text, target).splitlines()
        note = f"Translated from {data['language']} to {target}."

    # 4. Summary
    summary = summarize(transcript_text, target)

    # 5. Put everything together, save it, return it
    result = {
        "video_id": video_id,
        "output_language": target,
        "text_source": data["source"],
        "fallback_log": data["log"],
        "video_language": data["language"],
        "transcript": lines,
        "translation": translation,
        "translation_note": note,
        "summary": summary,
        "processing_seconds": round(time.time() - start_time, 1),
        "gemini_tokens": dict(USAGE),
        "estimated_cost_usd": round(estimated_cost(), 6),
        "from_cache": False,
    }
    save_result(video_id, target, result)
    return result