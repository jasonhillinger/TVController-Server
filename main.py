import os
from pathlib import Path

import uvicorn
from dotenv import load_dotenv

from fastapi import FastAPI

from routers.audio import router as audio_router
from routers.library import router as library_router
from routers.system import router as system_router
from routers.video import router as video_router

load_dotenv(Path(__file__).resolve().with_name(".env"))

HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))

app = FastAPI()

# Call using video-selector-api
app.include_router(library_router)
app.include_router(system_router)
app.include_router(audio_router)
app.include_router(video_router)


if __name__ == "__main__":
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
