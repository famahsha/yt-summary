"""Backup source: Gemini watches the YouTube video and writes the transcript."""
import re
from google.genai import types
from gemini_client import ask_gemini
from errors import NoSpeech


def to_seconds(time_text):
    """Turn '1:15' or '1:02:05' into seconds."""
    total = 0
    for part in time_text.split(":"):
        total = total * 60 + int(part)
    return total


def get_gemini_transcript(video_id):
    url = f"https://www.youtube.com/watch?v={video_id}"

    # 1. Our instructions to Gemini
    prompt = """Transcribe the speech in this video in its ORIGINAL spoken language. Do not translate.
First line: LANGUAGE: <two-letter code, for example ar or en>
Then one line per sentence, in this format: [m:ss] text
If there is no speech in the video, reply only: NO_SPEECH"""

    # 2. Send the YouTube link + our instructions together
    contents = types.Content(parts=[
        types.Part(file_data=types.FileData(file_uri=url)),
        types.Part(text=prompt),
    ])
    answer = ask_gemini(contents)

    # 3. No speech? Stop with a clear reason (no fake transcript)
    if "NO_SPEECH" in answer:
        raise NoSpeech("This video has no speech, so no summary was created.")

    # 4. Read Gemini's answer line by line
    language = "unknown"
    lines = []
    for row in answer.splitlines():
        row = row.strip()
        if row.upper().startswith("LANGUAGE:"):
            language = row.split(":", 1)[1].strip().lower()[:2]
        match = re.match(r"\[(\d+(?::\d{2}){1,2})\]\s*(.+)", row)   # finds "[1:15] text"
        if match:
            lines.append({"start": to_seconds(match.group(1)), "text": match.group(2)})

    if not lines:
        raise Exception("Gemini returned no transcript")

    # 5. Return the SAME standard package as YouTube captions
    return {"source": "Gemini (YouTube link)", "language": language, "lines": lines}