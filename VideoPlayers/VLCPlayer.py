from pathlib import Path
import subprocess

import SettingsController
from VideoPlayers.VideoPlayerInterface import VideoPlayerInterface
from OS.OSControllerFactory import create_os_controller


class VLCPlayer(VideoPlayerInterface):
    PROCESS_NAME = "vlc"

    def __init__(self, path: Path) -> None:
        self.path = path

    @classmethod
    def get_supported_formats(cls) -> str:
        listing = subprocess.run(
            [cls.PROCESS_NAME, "-l"],
            capture_output=True,
            text=True,
            check=True,
        )

        return listing.stdout

    @classmethod
    def get_process_name(cls) -> str:
        return cls.PROCESS_NAME

    def is_supported_file(self) -> bool:
        extension = self.path.suffix.lstrip('.').lower()
        return extension in self.get_supported_formats()

    def launch_video(self) -> None:
        # Logic to play the movie
        settings = SettingsController.SettingsController().config
        screen_number = settings.get("screen_number", 3)
        os_controller = create_os_controller()
        try:
            os_controller.kill_process_by_name(self.PROCESS_NAME)
        except subprocess.CalledProcessError as e:
            print(f"Could not kill VLC: {e.stderr}\n It is possible that VLC was not running, which is fine.")

        try:
            # done asynchronously to avoid blocking the main thread
            subprocess.Popen([self.PROCESS_NAME, "--fullscreen", f"--qt-fullscreen-screennumber={screen_number}", self.path])
        except subprocess.CalledProcessError as e:
            print(f"Error playing movie: {e.stderr}")

    def skip_forward(self, video_player: type[VideoPlayerInterface], seconds: int) -> None:
        os_controller = create_os_controller()
        try:
            os_controller.skip_forward_video(video_player, seconds)
        except subprocess.CalledProcessError as e:
            print(f"Error skipping forward: {e.stderr}")

    def skip_backward(self, video_player: type[VideoPlayerInterface], seconds: int) -> None:
        os_controller = create_os_controller()
        try:
            os_controller.skip_backward_video(video_player, seconds)
        except subprocess.CalledProcessError as e:
            print(f"Error skipping backward: {e.stderr}")