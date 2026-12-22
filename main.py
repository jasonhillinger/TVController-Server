import os
import subprocess
from pathlib import Path

from fastapi import Body, FastAPI, HTTPException
from dotenv import load_dotenv

import FileFinder
from OS.OSControllerFactory import create_os_controller
import SettingsController
from VideoPlayers.VideoPlayerFactory import (
    create_video_player,
    get_video_player_type,
)

load_dotenv()

MOVIE_DIRECTORY_ENV = os.getenv("DIRECTORY_MOVIES")
TV_DIRECTORY_ENV = os.getenv("DIRECTORY_TVSHOWS")
if not MOVIE_DIRECTORY_ENV or not TV_DIRECTORY_ENV:
    raise RuntimeError("DIRECTORY_MOVIES and DIRECTORY_TVSHOWS must be set in .env")

MOVIE_DIRECTORY = Path(MOVIE_DIRECTORY_ENV)
TV_DIRECTORY = Path(TV_DIRECTORY_ENV)

app = FastAPI()

# Call using video-selector-api

@app.post("/movies/{name}")
def launch_video(name: str):
    finder = FileFinder.FileFinder(MOVIE_DIRECTORY)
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

@app.post("/tv/{name}/{season}/{episode}")
def play_tv_show(name: str, season: int, episode: int):
    finder = FileFinder.FileFinder(TV_DIRECTORY)
    try:
        show_path = finder.find_tv_show(name, season, episode)
    except HTTPException as e:
        raise e

    print(f"File path found: {show_path}")

    print(show_path)
    player = create_video_player(show_path)

    player.launch_video()

    return {"message": f"Playing {show_path}."}

@app.get("/list/{type}")
def list_items(type: str):
    if type.lower() not in ["movies", "tv"]:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid type '{type}'. Must be 'movies' or 'tv'.",
        )

    directory = MOVIE_DIRECTORY if type.lower() == "movies" else TV_DIRECTORY
    finder = FileFinder.FileFinder(directory)

    items = finder.list_items()

    return {"items": items}

@app.get("/tv/seasons/{name}")
def list_seasons(name: str):
    finder = FileFinder.FileFinder(TV_DIRECTORY)
    seasons = finder.list_seasons(name)
    return {"seasons": seasons}

@app.get("/tv/seasons/{show_name}/{season}")
def list_show_for_season(show_name: str, season: int):
    print(f"Listing episodes for show '{show_name}', season {season}")
    finder = FileFinder.FileFinder(TV_DIRECTORY)
    found_episodes = finder.list_show_for_season(show_name, season)
    episodes = [
        episode
        for episode in found_episodes
        if not episode.lower().endswith((".srt", ".vtt"))
        if create_video_player(Path(episode)).is_supported_file()
    ]
    print(episodes)
    return {"episodes": episodes}

@app.post("/screen") 
def set_preferred_screen(screen_number: int = Body(..., embed=True)):
    settings_controller = SettingsController.SettingsController()
    settings_controller.update_setting(["screen_number"], screen_number)

    return {"message": f"Preferred screen set to {screen_number}."}

@app.post("/shutdown")
def shutdown():
    os_controller = create_os_controller()
    os_controller.shutdown(1)

    return {"message": f"Shutdown scheduled for 1 minute."}

@app.get("/audio")
def switch_audio_device():
    os_controller = create_os_controller()
    os_controller.use_next_audio_device()

    return {"message": "Switched to the next audio device."}

@app.post("/audio/increase-volume")
def increase_volume():
    os_controller = create_os_controller()
    os_controller.increase_volume()

    return {"message": f"Increased volume."}

@app.post("/audio/decrease-volume")
def decrease_volume():
    os_controller = create_os_controller()
    os_controller.decrease_volume()

    return {"message": f"Decreased volume."}

@app.post("/audio/mute-volume")
def mute_volume():
    os_controller = create_os_controller()
    os_controller.mute_volume()

    return {"message": f"Muted volume."}

@app.get("/audio/muted-status")
def mute_status():
    os_controller = create_os_controller()
    muted = os_controller.get_muted_status()

    return {"muted": muted}

@app.get("/audio/current-volume")
def get_current_volume():
    os_controller = create_os_controller()
    current_volume = os_controller.get_current_volume()

    return {"current_volume": current_volume}

@app.get("/video/status")
def get_video_status():
    os_controller = create_os_controller()
    video_player = get_video_player_type()
    try:
        status = os_controller.get_video_player_status(video_player)
    except Exception as e:
        status = "CLOSED"

    return {"status": status}

@app.post("/video/play")
def play_video():
    os_controller = create_os_controller()
    try:
        os_controller.play_video(get_video_player_type())
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to play video: {str(e)}",
        ) from e

    return {"message": "Video playback started."}

@app.post("/video/pause")
def pause_video():
    os_controller = create_os_controller()
    try:
        os_controller.pause_video(get_video_player_type())
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to pause video: {str(e)}",
        ) from e

    return {"message": "Video playback paused."}

@app.post("/kill-video-player")
def kill_video_player():
    video_player = get_video_player_type()
    process_name = video_player.get_process_name()
    os_controller = create_os_controller()

    try:
        os_controller.kill_video_player(video_player)
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to kill process '{process_name}': Is it running?",
        ) from e

    return {"message": f"Process '{process_name}' has been terminated."}

@app.post("/video/skip-forward")
def skip_forward(seconds: int = Body(10, embed=True, strict=True)):
    os_controller = create_os_controller()
    video_player = get_video_player_type()

    if os_controller.get_video_player_status(video_player) not in ["PLAYING", "PAUSED"]:
        raise HTTPException(
            status_code=400,
            detail="Cannot skip forward: Video player is not running.",
        )

    try:
        os_controller.skip_forward_video(video_player, seconds)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to skip forward: {str(e)}",
        ) from e

    return {"message": f"Skipped forward {seconds} seconds."}

@app.post("/video/skip-backward")
def skip_backward(seconds: int = Body(10, embed=True, strict=True)):
    os_controller = create_os_controller()
    video_player = get_video_player_type()

    if os_controller.get_video_player_status(video_player) not in ["PLAYING", "PAUSED"]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot skip backward: Video player is not running.",
        )

    try:
        os_controller.skip_backward_video(video_player, seconds)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to skip backward: {str(e)}",
        ) from e

    return {"message": f"Skipped backward {seconds} seconds."}