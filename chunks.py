"""Helper: split a long transcript into smaller pieces."""


def split_into_chunks(transcript_text, max_chars=15000):
    """Cut the transcript into pieces of about max_chars characters.
    We only cut BETWEEN lines, never in the middle of a sentence line."""
    chunks = []
    current = ""
    for line in transcript_text.splitlines():
        # If adding this line makes the piece too big, close the piece and start a new one
        if len(current) + len(line) > max_chars and current:
            chunks.append(current)
            current = ""
        current += line + "\n"
    if current:                     # don't forget the last piece
        chunks.append(current)
    return chunks