import subprocess

import SettingsController
from VideoPlayers.VideoPlayerInterface import VideoPlayerInterface


class VLCPlayer(VideoPlayerInterface):
    def __init__(self, path: str) -> None:
        self.path = path

    @staticmethod
    def get_supported_formats() -> str:
        listing = subprocess.run(
            ["vlc", "-l"],
            capture_output=True,
            text=True,
            check=True,
        )

        return listing.stdout

    def is_supported_file(self) -> bool:
        extension = self.path.split('.')[-1].lower()
        return extension in self.get_supported_formats()

    def play_movie(self) -> None:
        # Logic to play the movie
        settings = SettingsController.SettingsController().config
        screen_number = settings.get("screen_number", 3)
        try:
            subprocess.run(
                ["pkill", "-9", "vlc"],
                capture_output=True,
                text=True,
                check=True,
            )
        except subprocess.CalledProcessError as e:
            print(f"Could not kill VLC: {e.stderr}\n It is possible that VLC was not running, which is fine.")

        try:
            # done asynchronously to avoid blocking the main thread
            subprocess.Popen(["vlc", "--fullscreen", f"--qt-fullscreen-screennumber={screen_number}", self.path])
        except subprocess.CalledProcessError as e:
            print(f"Error playing movie: {e.stderr}")