from abc import ABC, abstractmethod


class VideoPlayerInterface(ABC):
    path: str

    @abstractmethod
    def __init__(self, path: str) -> None: ...

    @staticmethod
    @abstractmethod
    def get_supported_formats() -> str: ...

    @abstractmethod
    def is_supported_file(self) -> bool: ...

    @abstractmethod
    def play_movie(self) -> None: ...
