# YouTube Video Summary (PoC)

This is my proof of concept for the X14 Digital Media technical assessment.

You give it a YouTube link and choose English or Arabic. It returns:

- which source the text came from (and which sources were tried)
- the transcript with timestamps
- a translation into the chosen language
- a summary: one short paragraph and 4–8 key points with timestamps
- how long the run took and roughly how much it cost

The architecture and research part (Task 2) is in [`docs/architecture.pdf`](docs/architecture.pdf).

---

## How it works

**1. Getting the transcript.** I try three sources in order and stop at the first one that works:

| Order | Source | Why it is in this position |
|---|---|---|
| 1 | YouTube captions (`youtube-transcript-api`) | Free and fastest (1–2 s). Most videos have captions. |
| 2 | Gemini, reading the YouTube link directly | Works when a video has **no captions**. No audio download needed. |
| 3 | Supadata API | A separate company, so it still works if YouTube blocks us or Gemini is down. |

I did not use the official YouTube Data API for captions, because it only allows downloading captions of videos you own.

Some problems should not go to the next source, because the answer will not change: a private, removed or age-restricted video, or a video with no speech (for example only music). In those cases the app stops straight away and shows a clear message. It never makes up a summary.

**2. Translation.** The transcript is translated into the chosen language. Long transcripts are split into pieces of about 15,000 characters (always between lines, so a sentence is never cut in half). If the video is already in the chosen language, this step is skipped.

**3. Summary.** For short videos the summary is made in one step. For long videos I first make notes for each piece, then combine the notes into one final summary (map-reduce), so the summary covers the beginning, middle and end of the video.

**4. Cache.** Every result is saved in `results/<video_id>_<language>.json`. If the same video and language are requested again, the saved result is returned in 0 seconds at no cost.

**Gemini being busy.** During testing Gemini often answered "503 high demand". So every Gemini call is retried 3 times with growing waits (5, 10, 15 seconds), and then a backup model is used.

**Output language (my interpretation).** The transcript stays in the language that is spoken in the video. The translation and the summary are in the language the user selects.

---

## Setup

Tested on macOS with Python 3.12.

```bash
git clone <repo-url>
cd yt-summary
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then open `.env` and add your own keys:

| Key | Where to get it | Needed? |
|---|---|---|
| `GEMINI_API_KEY` | Google AI Studio (the free tier is enough) | Yes |
| `SUPADATA_API_KEY` | supadata.ai (free plan: 100 credits per month) | Optional. Without it, the third source is skipped. |

`.env` is listed in `.gitignore`, so no keys are in this repository.

## Running it

There are three ways to use the same pipeline (all of them call `process_video()` in `pipeline.py`).

**Web page (Streamlit)**, easiest for a demo:

```bash
python -m streamlit run app.py
```

**REST API (FastAPI)**, which is how a mobile app would call it:

```bash
python -m uvicorn api:app --reload
```

Then open http://127.0.0.1:8000/docs to try it in the browser, or call it directly:

```bash
curl -X POST http://127.0.0.1:8000/summarise \
  -H "Content-Type: application/json" \
  -d '{"link": "https://www.youtube.com/watch?v=Q2GLkMusXuU", "language": "en"}'
```

Errors such as a removed video or a video with no speech come back as HTTP 400 with the message.

**Terminal:**

```bash
python main.py
```

---

## Files

| File | What it does |
|---|---|
| `pipeline.py` | `process_video(link, language)`: runs every step and returns the result |
| `transcript.py` | The fallback chain over the three sources |
| `subtitles.py` | YouTube captions, reading the video ID from different link formats, access errors |
| `gemini_transcript.py` | Transcript from Gemini using the YouTube link |
| `supadata_transcript.py` | Transcript from the Supadata API |
| `gemini_client.py` | All Gemini calls: retries, backup model, token and cost counting |
| `translate.py` | Translation, piece by piece |
| `summary.py` | Summary and key points (map-reduce for long videos) |
| `chunks.py` | Splits a long transcript into pieces between lines |
| `cache.py` | Saves and loads results as JSON files |
| `errors.py` | `VideoNotAccessible` and `NoSpeech` |
| `app.py` | Streamlit page |
| `api.py` | FastAPI endpoint `POST /summarise` |
| `main.py` | Terminal version |
| `results/` | Saved results (cache), which are also my test evidence |
| `docs/architecture.pdf` | Task 2: architecture and research document |

---

## Test results

Tested on 24 December 2026, on my laptop, using the Streamlit page.

| # | Video | Output | Source used | Time | Cost | Result |
|---|---|---|---|---|---|---|
| 1 | English, with captions | Arabic | YouTube captions | 23.5 s | $0.0151 | Worked |
| 2 | Arabic, with captions | English | YouTube captions | 11.6 s | $0.0076 | Worked |
| 3 | Same Arabic video | Arabic | YouTube captions | 4.8 s | $0.0019 | Worked, translation skipped |
| 4 | Arabic, **captions disabled** | Arabic | Captions failed, then **Gemini** | 18.4 s | $0.0339 | Worked |
| 5 | English, **over 60 minutes** | Arabic | YouTube captions | 83.8 s | $0.0782 | Worked, key points from [0:14] to [57:41] |
| 6 | Piano music, no speech | English | – | – | – | Correct error: "This video has no speech, so no summary was created." |
| 7 | Video ID that does not exist | English | – | ~0 s | $0 | Correct error: "This video is unavailable (removed or doesn't exist)." No other sources were called. |
| 8 | Test 2 again | English | Cache | 0.0 s | $0 | Returned from cache |

**Test videos (links):**

| # | Link |
|---|---|
| 1 | https://www.youtube.com/watch?v=PGUdWfB8nLg |
| 2, 3, 8 | https://www.youtube.com/watch?v=Q2GLkMusXuU |
| 4 | https://www.youtube.com/watch?v=_MsNqyMmOlo |
| 5 | https://www.youtube.com/watch?v=Gb6RK32q4Qg |
| 6 | https://www.youtube.com/watch?v=Os47nMrjw_Y |
| 7 | https://www.youtube.com/watch?v=AAAAAAAAAAA (does not exist, on purpose) |

The full saved output of each successful run is in the `results/` folder.

I also tested the fallback chain by switching sources off one at a time: with captions off, Gemini was used; with captions and Gemini off, Supadata was used.

**How cost is calculated:** I count the real input and output tokens that Gemini reports for every call and multiply by the paid price of Gemini 3.5 flash-lite ($0.30 per 1M input tokens, $2.50 per 1M output tokens). I used the free tier, so I did not actually pay; the number shows what it would cost on the paid tier. Cost grows with video length: the 1-hour video cost about 10 times more than a short one, mostly because the whole hour was translated.

**Things I noticed while testing:**

- YouTube auto-captions in Arabic contain spelling mistakes. Gemini's Arabic transcript (test 4) was cleaner.
- Once, Gemini merged two lines during translation, which left one translated line empty.
- One Arabic word in a summary looked wrong to me. I can read Arabic script but I am not a native speaker, so a native speaker should review the Arabic output.
- Gemini returned 503 "high demand" many times; the retries and the backup model handled it, but it adds waiting time.

**Comparison with YouSumm** (tested on its iOS app with the same videos):

| Test | YouSumm | This PoC |
|---|---|---|
| Arabic video, captions disabled | "No subtitles for this video" | Worked through Gemini |
| Music only | "No subtitles for this video" (same message) | "This video has no speech…" |
| Video that does not exist | "Unknown error" | "This video is unavailable…" |
| Timestamps on key points | Not shown | Shown |

## Limitations

- It runs on my laptop and is not deployed. On a cloud server, YouTube usually blocks the captions library, which is one reason the other two sources exist.
- Gemini can only read **public** videos from a link, and this feature is still in preview, so its price and limits may change.
- The cost is an estimate from token counts, not from a real bill.
- The cache is a local JSON file. In production it would be Redis or a database.
- I could not find a public English video without captions: YouTube adds automatic captions to almost every English video. So the no-captions path was tested with an Arabic video (test 4), and with English videos by switching the captions source off in the code (Gemini took over).
- The Arabic output has not been reviewed by a native speaker yet.
- I did not use Whisper or other audio-based speech-to-text, because they need the audio file, and downloading audio from YouTube is against YouTube's terms. They could be added later for files that users upload themselves.

## Paid providers I recommend

No paid service was needed for the PoC: everything ran on free tiers (Gemini free tier, Supadata free plan, the free captions library). For production I recommend paying for these:

| Provider | Price | Why |
|---|---|---|
| Gemini 3.5 flash-lite (paid tier) | $0.30 input / $2.50 output per 1M tokens (half price with batch or flex) | One API for video, Arabic and English. My tests average about $0.03 per video. |
| Supadata Pro | $17 per month for 3,000 credits (1 credit per transcript) | An independent transcript source that keeps working if YouTube blocks our server. |
| Deepgram Nova-3 Arabic (later) | from about $0.0043 per minute | Built for Arabic dialects. Only for audio we are allowed to use, such as user uploads. |

More providers, the monthly cost for 500 videos per day, and the risks are in the architecture document.

## Time spent

About **14 hours** in total:

| Day | Work | Time |
|---|---|---|
| Tue 22 Dec | Reading the task, research, setup | ~1.5 h |
| Wed 23 Dec | Building the pipeline: captions, Gemini, Supadata, translation, summary, cache, Streamlit | ~6.5 h |
| Thu 24 Dec | Testing, YouSumm research, architecture document, FastAPI, README | ~6 h |
