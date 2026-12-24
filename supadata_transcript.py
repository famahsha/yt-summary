"""Backup source 2: Supadata (third-party transcript API)."""
import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("SUPADATA_API_KEY")
BASE_URL = "https://api.supadata.ai/v1/transcript"


def get_supadata_transcript(video_id):
    # 1. No key? Skip this source (don't crash)
    if not API_KEY:
        raise Exception("no Supadata API key (skipped)")

    headers = {"x-api-key": API_KEY}
    video_url = f"https://www.youtube.com/watch?v={video_id}"

    # 2. Ask Supadata for the existing transcript
    response = requests.get(BASE_URL, headers=headers, timeout=60,
                            params={"url": video_url, "mode": "native"})

    # 3. Long video? Supadata gives a job number; check every second until ready
    if response.status_code == 202:
        job_id = response.json()["jobId"]
        for _ in range(120):                      # wait up to about 2 minutes
            time.sleep(1)
            response = requests.get(f"{BASE_URL}/{job_id}", headers=headers, timeout=30)
            status = response.json().get("status")
            if status == "completed":
                break
            if status == "failed":
                raise Exception("Supadata job failed")
        else:
            raise Exception("Supadata took too long")
    elif response.status_code != 200:
        raise Exception(f"Supadata error {response.status_code}")

    # 4. Read the answer
    data = response.json()
    content = data.get("content") or []
    if not content:
        raise Exception("Supadata returned an empty transcript")

    # 5. Same standard package (Supadata times are in milliseconds -> divide by 1000)
    lines = [{"start": item["offset"] / 1000, "text": item["text"]} for item in content]
    return {
        "source": "Supadata API (third-party)",
        "language": (data.get("lang") or "unknown")[:2],
        "lines": lines,
    }