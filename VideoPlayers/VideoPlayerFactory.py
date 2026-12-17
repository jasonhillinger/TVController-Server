import os
from pathlib import Path

from dotenv import dotenv_values
from VideoPlayers.VLCPlayer import VLCPlayer
from VideoPlayers.VideoPlayerInterface import VideoPlayerInterface


_ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
_PLAYER_TYPES: dict[str, type[VideoPlayerInterface]] = {
    "vlc": VLCPlayer,
}


def _get_video_player_type() -> type[VideoPlayerInterface]:
    player_name = os.getenv("VIDEO_PLAYER", "").strip()
    if not player_name:
        player_name = dotenv_values(_ENV_FILE).get("VIDEO_PLAYER") or ""
    player_name = player_name.strip().lower()
    if not player_name:
        raise RuntimeError("VIDEO_PLAYER must be set in .env")

    try:
        player_type = _PLAYER_TYPES[player_name]
    except KeyError:
        supported_players = ", ".join(sorted(_PLAYER_TYPES))
        raise ValueError(
            f"Unsupported VIDEO_PLAYER '{player_name}'. "
            f"Supported values: {supported_players}."
        ) from None

    return player_type


def create_video_player(path: str) -> VideoPlayerInterface:
    return _get_video_player_type()(path)


def get_video_player_process_name() -> str:
    return _get_video_player_type().get_process_name()
