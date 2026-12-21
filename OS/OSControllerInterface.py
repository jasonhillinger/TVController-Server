from abc import ABC, abstractmethod

from AudioDevice import AudioDevice
from VideoPlayers.VideoPlayerInterface import VideoPlayerInterface

class OSControllerInterface(ABC):
    @abstractmethod
    def shutdown(self, min = 1) -> None: ...
    
    @abstractmethod
    def get_audio_devices(self) -> list[AudioDevice]: ...
    
    @abstractmethod
    def use_audio_device_by_name(self, name: str) -> None: ...

    @abstractmethod
    def use_next_audio_device(self) -> None: ...

    @abstractmethod
    def increase_volume(self) -> None: ...

    @abstractmethod
    def decrease_volume(self) -> None: ...

    @abstractmethod
    def mute_volume(self) -> None: ...

    @abstractmethod
    def get_current_volume(self) -> int: ...

    @abstractmethod
    def play_video(self, video_player: type[VideoPlayerInterface]) -> None: ...

    @abstractmethod
    def pause_video(self, video_player: type[VideoPlayerInterface]) -> None: ...

    @abstractmethod
    def get_video_player_status(self, video_player: type[VideoPlayerInterface]) -> str: ...

    @abstractmethod
    def kill_video_player(self, video_player: type[VideoPlayerInterface]) -> None: ...

    @abstractmethod
    def kill_process_by_name(self, process_name: str) -> None: ...

    @abstractmethod
    def skip_forward_video(self, video_player: type[VideoPlayerInterface], seconds: int) -> None: ...

    @abstractmethod
    def skip_backward_video(self, video_player: type[VideoPlayerInterface], seconds: int) -> None: ...