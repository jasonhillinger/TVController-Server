import re
import subprocess
from AudioDevice import AudioDevice
from VideoPlayers.VideoPlayerInterface import VideoPlayerInterface
from OS.OSControllerInterface import OSControllerInterface


class LinuxController(OSControllerInterface):
    def __init__(self):
        pass

    def shutdown(self, min = 1) -> None:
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

            number, name, module_name, info, status = line.split("\t")
            device = AudioDevice(
                number=int(number), 
                name=name, 
                module_name=module_name, 
                info=info, 
                status=status
            )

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

    def increase_volume(self) -> None:
        # Left as a var so it can be easily adjusted in the future if needed
        increment = 5
        subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"+{increment}%"], check=True)

    def decrease_volume(self) -> None:
        # Left as a var so it can be easily adjusted in the future if needed
        decrement = 5
        subprocess.run(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"-{decrement}%"], check=True)

    def get_muted_status(self) -> bool:
        output = subprocess.check_output(
            ["pactl", "get-sink-mute", "@DEFAULT_SINK@"], text=True
        )
        muted_status = re.search(r"Mute:\s+(\w+)", output)
        if not muted_status:
            raise ValueError("Could not parse mute status from output: " + output)
        
        return muted_status.group(1).lower().strip() == "yes"

    def mute_volume(self) -> None:
        subprocess.run(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"], check=True)

    def get_current_volume(self) -> int:
        output = subprocess.check_output(
            ["pactl", "get-sink-volume", "@DEFAULT_SINK@"], text=True
        )
        volume_percent = re.search(r"(\d+)%", output)
        if not volume_percent:
            raise ValueError("Could not parse volume from output: " + output)
        
        volume = int(volume_percent.group(1))
        return volume

    def _play_pause_toggle(self, video_player: type[VideoPlayerInterface]) -> None:
        subprocess.run(["playerctl", "-p", video_player.get_process_name(), "play-pause"], check=True)

    def play_video(self, video_player: type[VideoPlayerInterface]) -> None:
        #Linux handles play/pause toggle with the same command, so we can just call that here
        self._play_pause_toggle(video_player)

    def pause_video(self, video_player: type[VideoPlayerInterface]) -> None:
        #Linux handles play/pause toggle with the same command, so we can just call that here
        self._play_pause_toggle(video_player)

    def get_video_player_status(self, video_player: type[VideoPlayerInterface]) -> str:
        result = subprocess.run(
            ["playerctl", "-p", video_player.get_process_name(), "status"],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            return "CLOSED"  # If the command fails, we assume the player is stopped

        status = result.stdout.strip().upper()
        # We should never get STOPPED
        if status not in ["PLAYING", "PAUSED"]:
            raise ValueError(f"Unexpected status '{status}' for {video_player.get_process_name()}")

        return status

    def kill_video_player(self, video_player: type[VideoPlayerInterface]) -> None:
        self.kill_process_by_name(video_player.get_process_name())

    def kill_process_by_name(self, process_name: str) -> None:
        subprocess.run(["pkill", "-9", process_name], check=True)

    def skip_forward_video(self, video_player: type[VideoPlayerInterface], seconds: int) -> None:
        subprocess.run(["playerctl", f"--player={video_player.get_process_name()}", "position", f"{seconds}+"], check=True)

    def skip_backward_video(self, video_player: type[VideoPlayerInterface], seconds: int) -> None:
        subprocess.run(["playerctl", f"--player={video_player.get_process_name()}", "position", f"{seconds}-"], check=True)