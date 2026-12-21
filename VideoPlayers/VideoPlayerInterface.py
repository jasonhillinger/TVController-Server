from abc import ABC, abstractmethod
from pathlib import Path
from typing import ClassVar


class VideoPlayerInterface(ABC):
    path: Path
    PROCESS_NAME: ClassVar[str]

    @abstractmethod
    def __init__(self, path: Path) -> None: ...

    @classmethod
    @abstractmethod
    def get_supported_formats(cls) -> str: ...

    @abstractmethod
    def is_supported_file(self) -> bool: ...

    @abstractmethod
    def launch_video(self) -> None: ...

    @classmethod
    @abstractmethod
    def get_process_name(cls) -> str: ...

    @abstractmethod
    def skip_forward(self, video_player: type[VideoPlayerInterface], seconds: int) -> None: ...

    @abstractmethod
    def skip_backward(self, video_player: type[VideoPlayerInterface], seconds: int) -> None: ...