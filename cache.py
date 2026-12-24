"""Save results to files, and load them again (cache)."""
import json
import os

CACHE_FOLDER = "results"


def cache_path(video_id, target):
    """Each video + language gets its own file, e.g. results/Q2GLkMusXuU_en.json"""
    return os.path.join(CACHE_FOLDER, f"{video_id}_{target}.json")


def load_result(video_id, target):
    """Return the saved result if we processed this video + language before, else None."""
    path = cache_path(video_id, target)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return None


def save_result(video_id, target, result):
    """Save the full result as a JSON file."""
    os.makedirs(CACHE_FOLDER, exist_ok=True)
    with open(cache_path(video_id, target), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)