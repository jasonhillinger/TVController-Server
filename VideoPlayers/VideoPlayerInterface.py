from typing import Protocol


class VideoPlayerInterface(Protocol):
    path: str

    def __init__(self, path: str) -> None: ...

    @staticmethod
    def get_supported_formats() -> str: ...

    def is_supported_file(self) -> bool: ...

    def play_movie(self) -> None: ...
