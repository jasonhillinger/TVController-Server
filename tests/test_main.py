import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, patch

from fastapi.testclient import TestClient

import main
from SettingsController import SettingsController
from VideoPlayers.VLCPlayer import VLCPlayer


class MainEndpointTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.movies_directory = self.root / "Movies"
        self.tv_directory = self.root / "TVshows"
        self.movie_directory = self.movies_directory / "The.Matrix.Resurrections"
        self.season_directory = (
            self.tv_directory / "House.Of.The.Dragon" / "Season.1"
        )

        self.movie_directory.mkdir(parents=True)
        self.season_directory.mkdir(parents=True)
        (self.movie_directory / "The.Matrix.Resurrections.mp4").touch()
        (self.movie_directory / "The.Matrix.Resurrections.srt").touch()
        (self.season_directory / "House Of The Dragon S01E01.mp4").touch()
        (self.season_directory / "House Of The Dragon S01E01.srt").touch()

        self.previous_movies_directory = main.MOVIE_DIRECTORY
        self.previous_tv_directory = main.TV_DIRECTORY
        main.MOVIE_DIRECTORY = str(self.movies_directory)
        main.TV_DIRECTORY = str(self.tv_directory)
        self.video_player_environment = patch.dict(
            os.environ, {"VIDEO_PLAYER": "vlc"}
        )
        self.video_player_environment.start()

        self.supported_formats_patch = patch.object(
            VLCPlayer,
            "is_supported_file",
            lambda player: Path(player.path).suffix.lower() in {".mp4", ".mkv"},
        )
        self.launch_video_patch = patch.object(
            VLCPlayer, "launch_video"
        )
        self.shutdown_patch = patch.object(
            main.OSController.OSController, "shutdown"
        )
        self.switch_audio_patch = patch.object(
            main.OSController.OSController, "use_next_audio_device"
        )
        self.supported_formats_patch.start()
        self.launch_video_mock = self.launch_video_patch.start()
        self.shutdown_mock = self.shutdown_patch.start()
        self.switch_audio_mock = self.switch_audio_patch.start()

        self.client = TestClient(main.app)

    def tearDown(self):
        self.client.close()
        self.video_player_environment.stop()
        self.switch_audio_patch.stop()
        self.shutdown_patch.stop()
        self.launch_video_patch.stop()
        self.supported_formats_patch.stop()
        main.MOVIE_DIRECTORY = self.previous_movies_directory
        main.TV_DIRECTORY = self.previous_tv_directory
        self.temporary_directory.cleanup()

    def test_launch_video_uses_supported_file_without_launching_vlc(self):
        response = self.client.post("/movies/The.Matrix.Resurrections")

        movie_path = str(
            self.movie_directory / "The.Matrix.Resurrections.mp4"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": f"Playing {movie_path}."})
        self.launch_video_mock.assert_called_once()

    def test_play_tv_episode_without_launching_vlc(self):
        response = self.client.post("/tv/House.Of.The.Dragon/1/1")

        episode_path = str(
            self.season_directory / "House Of The Dragon S01E01.mp4"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": f"Playing {episode_path}."})
        self.launch_video_mock.assert_called_once()

    def test_list_movies(self):
        response = self.client.get("/list/movies")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"items": ["The.Matrix.Resurrections"]})

    def test_list_tv_shows(self):
        response = self.client.get("/list/tv")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"items": ["House.Of.The.Dragon"]})

    def test_list_items_rejects_unknown_type(self):
        response = self.client.get("/list/music")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(),
            {"detail": "Invalid type 'music'. Must be 'movies' or 'tv'."},
        )

    def test_list_seasons(self):
        response = self.client.get("/tv/seasons/House.Of.The.Dragon")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"seasons": ["Season.1"]})

    def test_list_season_episodes_excludes_subtitles(self):
        response = self.client.get("/tv/seasons/House.Of.The.Dragon/1")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"episodes": ["House Of The Dragon S01E01.mp4"]},
        )

    def test_set_preferred_screen_updates_settings_in_temporary_file(self):
        settings_file = self.root / "settings.json"
        settings_file.write_text('{"screen_number": 1}\n', encoding="utf-8")
        settings_controller = SettingsController(str(settings_file))

        with patch.object(
            main.SettingsController,
            "SettingsController",
            return_value=settings_controller,
        ):
            response = self.client.post("/screen", json={"screen_number": 2})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Preferred screen set to 2."}
        )
        self.assertEqual(
            json.loads(settings_file.read_text(encoding="utf-8")),
            {"screen_number": 2},
        )

    def test_shutdown_endpoint_is_stubbed(self):
        response = self.client.post("/shutdown")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Shutdown scheduled for 1 minute."}
        )
        self.shutdown_mock.assert_called_once_with(1)

    def test_audio_endpoint_is_stubbed(self):
        response = self.client.get("/audio")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Switched to the next audio device."},
        )
        self.switch_audio_mock.assert_called_once_with()

    def test_play_video_endpoint_delegates_to_os_controller(self):
        with patch.object(
            main.OSController.OSController, "play_video"
        ) as play_video_mock:
            response = self.client.post("/video/play")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Video playback started."}
        )
        play_video_mock.assert_called_once_with(VLCPlayer)

    def test_pause_video_endpoint_delegates_to_os_controller(self):
        with patch.object(
            main.OSController.OSController, "pause_video"
        ) as pause_video_mock:
            response = self.client.post("/video/pause")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Video playback paused."}
        )
        pause_video_mock.assert_called_once_with(VLCPlayer)

    def test_os_controller_uses_player_identity_for_transport_commands(self):
        os_controller = main.OSController.OSController()
        with patch("OSController.subprocess.run") as run_mock:
            os_controller.play_video(VLCPlayer)
            os_controller.pause_video(VLCPlayer)

        self.assertEqual(
            run_mock.call_args_list,
            [
                call(["playerctl", "-p", "vlc", "play-pause"], check=True),
                call(["playerctl", "-p", "vlc", "play-pause"], check=True),
            ],
        )


if __name__ == "__main__":
    unittest.main()
