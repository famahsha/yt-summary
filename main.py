"""Terminal version: asks for input, calls the pipeline, prints the result."""
from pipeline import process_video
from errors import VideoNotAccessible, NoSpeech


def show(result):
    """Print the result (Terminal shows the first 10 lines; the JSON file has everything)."""
    if result["from_cache"]:
        print("\n⚡ Loaded from cache (processed before). No YouTube or Gemini calls.")
    print("\nText source:", result["text_source"])
    print("Fallback log:", result["fallback_log"])
    print("Video language:", result["video_language"])
    print("\n===== TRANSCRIPT (original language, first 10 lines) =====")
    print("\n".join(result["transcript"][:10]))
    print("\n===== TRANSLATION (first 10 lines) =====")
    print("\n".join(result["translation"][:10]) if result["translation"] else result["translation_note"])
    print("\n===== SUMMARY =====\n")
    print(result["summary"])
    print("\n===== PROCESSING TIME AND COST =====")
    print(f"Processing time: {result['processing_seconds']} seconds")
    print(f"Estimated cost: ${result['estimated_cost_usd']:.4f}")
    print(f"\nFull result saved to results/{result['video_id']}_{result['output_language']}.json")


link = input("Paste the YouTube link: ")
target = input("Output language (en or ar): ").strip()

try:
    show(process_video(link, target))
except (VideoNotAccessible, NoSpeech, ValueError) as e:
    print("\n❌", e)
except Exception as e:
    print("\n❌ Sorry, something went wrong:", e)