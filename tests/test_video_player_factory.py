import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from VideoPlayers.VideoPlayerFactory import (
    create_video_player,
    get_video_player_process_name,
)
from VideoPlayers.VLCPlayer import VLCPlayer
from VideoPlayers.VideoPlayerInterface import VideoPlayerInterface


class VideoPlayerFactoryTests(unittest.TestCase):
    def test_incomplete_player_cannot_be_instantiated(self):
        class IncompletePlayer(VideoPlayerInterface):
            def __init__(self, path: str) -> None:
                self.path = path

        with self.assertRaisesRegex(TypeError, "abstract"):
            type.__call__(IncompletePlayer, "sample.mp4")

    def test_reads_player_from_dotenv_when_not_in_process_environment(self):
        with tempfile.TemporaryDirectory() as directory:
            env_file = Path(directory) / ".env"
            env_file.write_text('VIDEO_PLAYER="vlc"\n', encoding="utf-8")
            with (
                patch.dict(os.environ, {"VIDEO_PLAYER": ""}),
                patch("VideoPlayers.VideoPlayerFactory._ENV_FILE", env_file),
            ):
                player = create_video_player("sample.mp4")

        self.assertIsInstance(player, VLCPlayer)
        self.assertEqual(player.path, "sample.mp4")

    def test_gets_process_name_without_creating_a_player_instance(self):
        with patch.dict(os.environ, {"VIDEO_PLAYER": "vlc"}):
            self.assertEqual(get_video_player_process_name(), "vlc")

    def test_rejects_unsupported_player(self):
        with patch.dict(os.environ, {"VIDEO_PLAYER": "mpv"}):
            with self.assertRaisesRegex(
                ValueError, "Unsupported VIDEO_PLAYER 'mpv'"
            ):
                create_video_player("sample.mp4")

    def test_requires_player_configuration(self):
        with (
            patch.dict(os.environ, {"VIDEO_PLAYER": ""}),
            patch(
                "VideoPlayers.VideoPlayerFactory.dotenv_values",
                return_value={},
            ),
        ):
            with self.assertRaisesRegex(
                RuntimeError, "VIDEO_PLAYER must be set in .env"
            ):
                create_video_player("sample.mp4")


if __name__ == "__main__":
    unittest.main()
