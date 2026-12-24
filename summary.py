"""Make the summary: one paragraph + 4-8 key points with timestamps.
Long videos use map-reduce: notes for each piece, then one final summary."""
from gemini_client import ask_gemini, LANG_NAMES
from chunks import split_into_chunks

# The rules for the final summary (used for short AND long videos)
FINAL_RULES = """Use ONLY the information below. Do not add outside facts.
Write one short paragraph, then 4 to 8 key points.
Start each key point with its [timestamp]."""


def summarize(transcript_text, target):
    lang = LANG_NAMES[target]
    pieces = split_into_chunks(transcript_text)

    # SHORT video: one piece -> summarise directly (like before)
    if len(pieces) == 1:
        return ask_gemini(f"""Summarise this video transcript in {lang}.
{FINAL_RULES}

{transcript_text}""")

    # LONG video, step 1 (MAP): short notes for each piece
    notes = []
    for number, piece in enumerate(pieces, start=1):
        print(f"  Making notes for piece {number}/{len(pieces)}...")
        notes.append(ask_gemini(f"""Write short notes (maximum 8 bullet points) about this PART of a video transcript, in {lang}.
Start each bullet with the [timestamp] where the point is said.
Use ONLY information from this part.

{piece}"""))

    # LONG video, step 2 (REDUCE): combine all notes into ONE final summary
    print("  Combining notes into the final summary...")
    all_notes = "\n\n".join(notes)
    return ask_gemini(f"""These are notes from all parts of one video, in time order.
Write the final summary of the WHOLE video in {lang}.
{FINAL_RULES}
Choose key points from the beginning, middle and end of the video.

{all_notes}""")