import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

MOVIE_DIRECTORY_ENV = os.getenv("DIRECTORY_MOVIES")
TV_DIRECTORY_ENV = os.getenv("DIRECTORY_TVSHOWS")
if not MOVIE_DIRECTORY_ENV or not TV_DIRECTORY_ENV:
    raise RuntimeError("DIRECTORY_MOVIES and DIRECTORY_TVSHOWS must be set in .env")

MOVIE_DIRECTORY = Path(MOVIE_DIRECTORY_ENV)
TV_DIRECTORY = Path(TV_DIRECTORY_ENV)
