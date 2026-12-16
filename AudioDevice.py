from dataclasses import dataclass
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
