import subprocess
from AudioDevice import AudioDevice
from VideoPlayers.VideoPlayerInterface import VideoPlayerInterface


class OSController:
    def __init__(self):
        pass

    def shutdown(self, min = 1):
        subprocess.run(["shutdown", f"{min}"], check=True)

    def get_audio_devices(self) -> list[AudioDevice]:
        result = subprocess.run(
            ["pactl", "list", "short", "sinks"],
            capture_output=True,
            text=True,
            check=True,
        )
        audio_devices = []
        for line in result.stdout.splitlines():
            if not line:
                continue
            device = AudioDevice.from_pactl_line(line)
            if device.is_valid():
                audio_devices.append(device)
        return audio_devices

    def use_audio_device_by_name(self, name: str) -> None:
        print(f"Switching to audio device: {name}")
        subprocess.run(["pactl", "set-default-sink", name], check=True)

    def use_next_audio_device(self) -> None:
        audio_devices = self.get_audio_devices()
        if not audio_devices:
            return

        for index, audio_device in enumerate(audio_devices):
            if audio_device.is_running():
                next_index = (index + 1) % len(audio_devices)
                self.use_audio_device_by_name(audio_devices[next_index].name)
                return

        self.use_audio_device_by_name(audio_devices[0].name)

    def kill_video_player(self, video_player: VideoPlayerInterface) -> None:
        video_player_process_name = video_player.get_process_name()
        self.kill_process_by_name(video_player_process_name)

    def kill_process_by_name(self, process_name: str) -> None:
            subprocess.run(["pkill", "-9", process_name], check=True)