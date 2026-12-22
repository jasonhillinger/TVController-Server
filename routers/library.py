from pathlib import Path

from fastapi import APIRouter, HTTPException

import config
import FileFinder
from VideoPlayers.VideoPlayerFactory import create_video_player

router = APIRouter()


@router.post("/movies/{name}")
def launch_video(name: str):
    finder = FileFinder.FileFinder(config.MOVIE_DIRECTORY)
    try:
        movie_path = finder.find_movie(name)
    except HTTPException as e:
        raise e

    print(f"File path found: {movie_path}")

    player = create_video_player(movie_path)
    if not player.is_supported_file():
        raise HTTPException(
            status_code=400,
            detail=f"The file '{movie_path}' is not a supported movie format.",
        )

    player.launch_video()

    return {"message": f"Playing {movie_path}."}


@router.post("/tv/{name}/{season}/{episode}")
def play_tv_show(name: str, season: int, episode: int):
    finder = FileFinder.FileFinder(config.TV_DIRECTORY)
    try:
        show_path = finder.find_tv_show(name, season, episode)
    except HTTPException as e:
        raise e

    print(f"File path found: {show_path}")

    print(show_path)
    player = create_video_player(show_path)

    player.launch_video()

    return {"message": f"Playing {show_path}."}


@router.get("/list/{type}")
def list_items(type: str):
    if type.lower() not in ["movies", "tv"]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid type '{type}'. Must be 'movies' or 'tv'.",
        )

    directory = (
        config.MOVIE_DIRECTORY if type.lower() == "movies" else config.TV_DIRECTORY
    )
    finder = FileFinder.FileFinder(directory)

    items = finder.list_items()

    return {"items": items}


@router.get("/tv/seasons/{name}")
def list_seasons(name: str):
    finder = FileFinder.FileFinder(config.TV_DIRECTORY)
    seasons = finder.list_seasons(name)
    return {"seasons": seasons}


@router.get("/tv/seasons/{show_name}/{season}")
def list_show_for_season(show_name: str, season: int):
    print(f"Listing episodes for show '{show_name}', season {season}")
    finder = FileFinder.FileFinder(config.TV_DIRECTORY)
    found_episodes = finder.list_show_for_season(show_name, season)
    episodes = [
        episode
        for episode in found_episodes
        if not episode.lower().endswith((".srt", ".vtt"))
        if create_video_player(Path(episode)).is_supported_file()
    ]
    print(episodes)
    return {"episodes": episodes}
