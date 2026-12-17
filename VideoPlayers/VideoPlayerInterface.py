from abc import ABC, abstractmethod
from typing import ClassVar


class VideoPlayerInterface(ABC):
    path: str
    PROCESS_NAME: ClassVar[str]

    @abstractmethod
    def __init__(self, path: str) -> None: ...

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
