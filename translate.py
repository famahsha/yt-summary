"""Translate the transcript piece by piece, keeping every timestamp."""
from gemini_client import ask_gemini, LANG_NAMES
from chunks import split_into_chunks


def translate(transcript_text, target):
    pieces = split_into_chunks(transcript_text)     # 1. cut into pieces
    translated_pieces = []

    for number, piece in enumerate(pieces, start=1):  # 2. translate each piece
        print(f"  Translating piece {number}/{len(pieces)}...")
        translated = ask_gemini(f"""
Translate this transcript into {LANG_NAMES[target]}.
Keep every [timestamp] exactly as it is, one line per input line.
Do not add or remove anything.

{piece}
""")
        translated_pieces.append(translated)

    return "\n".join(translated_pieces)              # 3. join them back together