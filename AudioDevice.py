from typing import ClassVar

import SettingsController


class AudioDevice:
    number: int
    name: str
    module_name: str
    info: str
    status: str

    INVALID_AUDIO_DEVICE_NAMES: ClassVar[frozenset[str]] = frozenset()

    def __init__(
        self,
        number: int,
        name: str,
        module_name: str,
        info: str,
        status: str,
    ):
        self.number = number
        self.name = name.strip()
        self.module_name = module_name.strip()
        self.info = info.strip()
        self.status = status.strip().upper()

    @classmethod
    def reload_invalid_names(cls, config: dict | None = None) -> None:
        if config is None:
            config = SettingsController.SettingsController().config

        if config is None:
            raise ValueError("SettingsController config is None")
        
        invalid_names = config.get("invalid_audio_devices", [])

        if not isinstance(invalid_names, list):
            raise ValueError(
                "invalid_audio_devices must be a list of device name strings"
            )
        if not all(isinstance(name, str) for name in invalid_names):
            raise ValueError(
                "invalid_audio_devices must contain only device name strings"
            )

        cls.INVALID_AUDIO_DEVICE_NAMES = frozenset(invalid_names)

    def is_running(self) -> bool:
        return self.status == "RUNNING"

    def is_valid(self) -> bool:
        return self.name not in self.INVALID_AUDIO_DEVICE_NAMES


AudioDevice.reload_invalid_names()
