import platform

from OS.LinuxController import LinuxController
from OS.OSControllerInterface import OSControllerInterface


def create_os_controller() -> OSControllerInterface:
    current_os = platform.system()
    if current_os == "Linux":
        return LinuxController()
    if current_os == "Windows":
        raise NotImplementedError("Windows OS controller is not implemented.")
    if current_os == "Darwin":
        raise NotImplementedError("macOS OS controller is not implemented.")

    raise NotImplementedError(f"OS controller is not implemented for {current_os}.")