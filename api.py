from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from pipeline import process_video
from errors import VideoNotAccessible, NoSpeech

app = FastAPI(title="YouTube Video Summary API")


class SummaryRequest(BaseModel):
    link: str
    language: str = "en"


@app.get("/")
def home():
    return {"message": "YouTube Video Summary API. Go to /docs to try it."}


@app.post("/summarise")
def summarise(request: SummaryRequest):
    try:
        return process_video(request.link, request.language)
    except (VideoNotAccessible, NoSpeech, ValueError) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Something went wrong: {e}")