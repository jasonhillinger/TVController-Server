from dataclasses import dataclass
import subprocess
from typing import ClassVar


@dataclass(frozen=True)
class AudioDevice:
    number: int
    name: str
    module_name: str
    info: str
    status: str

    INVALID_AUDIO_DEVICE_NAMES: ClassVar[frozenset[str]] = frozenset(
        {"alsa_output.pci-0000_06_00.1.hdmi-stereo"}
    )

    @classmethod
    def from_pactl_line(cls, line: str) -> "AudioDevice":
        number, name, module_name, info, status = line.split("\t")
        return cls(
            number=int(number),
            name=name.strip(),
            module_name=module_name.strip(),
            info=info.strip(),
            status=status.strip(),
        )

    def is_running(self) -> bool:
        return self.status == "RUNNING"

    def is_valid(self) -> bool:
        return self.name not in self.INVALID_AUDIO_DEVICE_NAMES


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
