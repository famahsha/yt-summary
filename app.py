"""Streamlit web page: the demo screen. Uses the same pipeline as main.py."""
import streamlit as st
from pipeline import process_video
from errors import VideoNotAccessible, NoSpeech

st.set_page_config(page_title="YouTube Video Summary", page_icon="🎬")
st.title("🎬 YouTube Video Summary")
st.write("Paste a YouTube link and choose the output language.")

# 1. Inputs (same two inputs as the PDF: link + language)
link = st.text_input("YouTube link")
target = st.radio("Output language", ["en", "ar"], horizontal=True,
                  format_func=lambda code: "English" if code == "en" else "Arabic")

# 2. When the button is clicked, run the pipeline
if st.button("Summarise", type="primary") and link:
    try:
        with st.spinner("Working... long videos or videos without subtitles take longer."):
            result = process_video(link, target)
    except (VideoNotAccessible, NoSpeech, ValueError) as e:
        st.error(f"❌ {e}")
        st.stop()
    except Exception as e:
        st.error(f"❌ Sorry, something went wrong: {e}")
        st.stop()

    # 3. Show the results
    if result["from_cache"]:
        st.success("⚡ Loaded from cache: no YouTube or Gemini calls.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Processing time", f"{result['processing_seconds']} s")
    col2.metric("Estimated cost", f"${result['estimated_cost_usd']:.4f}")
    col3.metric("Video language", result["video_language"])
    st.caption(f"Text source: {result['text_source']}")

    st.subheader("Summary")
    st.markdown(result["summary"])

    with st.expander("Transcript (original language)"):
        st.text("\n".join(result["transcript"]))

    with st.expander("Translation"):
        st.write(result["translation_note"])
        if result["translation"]:
            st.text("\n".join(result["translation"]))

    with st.expander("Fallback log (which sources were tried)"):
        for step in result["fallback_log"]:
            st.write("•", step)