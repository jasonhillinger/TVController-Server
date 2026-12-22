import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, patch

from fastapi.testclient import TestClient

import config
import main
from OS.LinuxController import LinuxController
from SettingsController import SettingsController
from VideoPlayers.VLCPlayer import VLCPlayer
from routers import system as system_routes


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

        self.previous_movies_directory = config.MOVIE_DIRECTORY
        self.previous_tv_directory = config.TV_DIRECTORY
        config.MOVIE_DIRECTORY = self.movies_directory
        config.TV_DIRECTORY = self.tv_directory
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
            LinuxController, "shutdown"
        )
        self.switch_audio_patch = patch.object(
            LinuxController, "use_next_audio_device"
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
        config.MOVIE_DIRECTORY = self.previous_movies_directory
        config.TV_DIRECTORY = self.previous_tv_directory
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
            system_routes.SettingsController,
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
            LinuxController, "play_video"
        ) as play_video_mock:
            response = self.client.post("/video/play")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Video playback started."}
        )
        play_video_mock.assert_called_once_with(VLCPlayer)

    def test_pause_video_endpoint_delegates_to_os_controller(self):
        with patch.object(
            LinuxController, "pause_video"
        ) as pause_video_mock:
            response = self.client.post("/video/pause")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Video playback paused."}
        )
        pause_video_mock.assert_called_once_with(VLCPlayer)

    def test_skip_forward_endpoint_defaults_to_10_seconds(self):
        with (
            patch.object(
                LinuxController,
                "get_video_player_status",
                return_value="PLAYING",
            ),
            patch.object(LinuxController, "skip_forward_video") as skip_forward_mock,
        ):
            response = self.client.post("/video/skip-forward")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Skipped forward 10 seconds."},
        )
        skip_forward_mock.assert_called_once_with(VLCPlayer, 10)

    def test_skip_backward_endpoint_defaults_to_10_seconds(self):
        with (
            patch.object(
                LinuxController,
                "get_video_player_status",
                return_value="PLAYING",
            ),
            patch.object(LinuxController, "skip_backward_video") as skip_backward_mock,
        ):
            response = self.client.post("/video/skip-backward")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Skipped backward 10 seconds."},
        )
        skip_backward_mock.assert_called_once_with(VLCPlayer, 10)

    def test_skip_forward_endpoint_accepts_custom_seconds(self):
        with (
            patch.object(
                LinuxController,
                "get_video_player_status",
                return_value="PAUSED",
            ),
            patch.object(LinuxController, "skip_forward_video") as skip_forward_mock,
        ):
            response = self.client.post(
                "/video/skip-forward",
                json={"seconds": 30},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"message": "Skipped forward 30 seconds."},
        )
        skip_forward_mock.assert_called_once_with(VLCPlayer, 30)

    def test_skip_endpoints_reject_stopped_player(self):
        routes = (
            ("/video/skip-forward", "Cannot skip forward: Video player is not running."),
            ("/video/skip-backward", "Cannot skip backward: Video player is not running."),
        )
        for endpoint, expected_detail in routes:
            with self.subTest(endpoint=endpoint):
                with (
                    patch.object(
                        LinuxController,
                        "get_video_player_status",
                        return_value="CLOSED",
                    ),
                    patch.object(LinuxController, "skip_forward_video") as forward_mock,
                    patch.object(LinuxController, "skip_backward_video") as backward_mock,
                ):
                    response = self.client.post(endpoint)

                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.json()["detail"], expected_detail)
                forward_mock.assert_not_called()
                backward_mock.assert_not_called()

    def test_skip_command_failure_is_not_reported_as_stopped_player(self):
        with (
            patch.object(
                LinuxController,
                "get_video_player_status",
                return_value="PLAYING",
            ),
            patch.object(
                LinuxController,
                "skip_forward_video",
                side_effect=subprocess.CalledProcessError(
                    1,
                    ["playerctl"],
                ),
            ),
        ):
            response = self.client.post("/video/skip-forward")

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json()["detail"],
            "Failed to skip forward: Command '['playerctl']' returned non-zero exit status 1.",
        )

    def test_skip_endpoints_reject_non_integer_seconds(self):
        for endpoint in ("/video/skip-forward", "/video/skip-backward"):
            with self.subTest(endpoint=endpoint):
                response = self.client.post(
                    endpoint,
                    json={"seconds": "15"},
                )

                self.assertEqual(response.status_code, 422)

    def test_os_controller_uses_player_identity_for_transport_commands(self):
        os_controller = LinuxController()
        with patch("OS.LinuxController.subprocess.run") as run_mock:
            os_controller.play_video(VLCPlayer)
            os_controller.pause_video(VLCPlayer)

        self.assertEqual(
            run_mock.call_args_list,
            [
                call(["playerctl", "-p", "vlc", "play-pause"], check=True),
                call(["playerctl", "-p", "vlc", "play-pause"], check=True),
            ],
        )

    def test_video_player_status_returns_closed_when_playerctl_fails(self):
        os_controller = LinuxController()
        playerctl_result = subprocess.CompletedProcess(
            args=["playerctl"],
            returncode=1,
            stdout="",
            stderr="No players found",
        )

        with patch(
            "OS.LinuxController.subprocess.run",
            return_value=playerctl_result,
        ) as run_mock:
            status = os_controller.get_video_player_status(VLCPlayer)

        self.assertEqual(status, "CLOSED")
        run_mock.assert_called_once_with(
            ["playerctl", "-p", "vlc", "status"],
            capture_output=True,
            text=True,
            check=False,
        )


if __name__ == "__main__":
    unittest.main()
