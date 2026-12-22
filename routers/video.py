import subprocess

from fastapi import APIRouter, Body, HTTPException

from OS.OSControllerFactory import create_os_controller
from VideoPlayers.VideoPlayerFactory import get_video_player_type

router = APIRouter()


@router.get("/video/status")
def get_video_status():
    os_controller = create_os_controller()
    video_player = get_video_player_type()
    try:
        status = os_controller.get_video_player_status(video_player)
    except Exception:
        status = "CLOSED"

    return {"status": status}


@router.post("/video/play")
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


@router.post("/video/pause")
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


@router.post("/kill-video-player")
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


@router.post("/video/skip-forward")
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


@router.post("/video/skip-backward")
def skip_backward(seconds: int = Body(10, embed=True, strict=True)):
    os_controller = create_os_controller()
    video_player = get_video_player_type()

    if os_controller.get_video_player_status(video_player) not in ["PLAYING", "PAUSED"]:
        raise HTTPException(
            status_code=400,
            detail="Cannot skip backward: Video player is not running.",
        )

    try:
        os_controller.skip_backward_video(video_player, seconds)
    except subprocess.CalledProcessError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to skip backward: {str(e)}",
        ) from e

    return {"message": f"Skipped backward {seconds} seconds."}
