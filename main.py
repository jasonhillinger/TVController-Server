from fastapi import FastAPI

from routers.audio import router as audio_router
from routers.library import router as library_router
from routers.system import router as system_router
from routers.video import router as video_router

app = FastAPI()

# Call using video-selector-api
app.include_router(library_router)
app.include_router(system_router)
app.include_router(audio_router)
app.include_router(video_router)
