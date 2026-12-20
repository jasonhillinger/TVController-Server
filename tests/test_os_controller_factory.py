import unittest
from unittest.mock import patch

from OS.LinuxController import LinuxController
from OS.OSControllerFactory import create_os_controller


class OSControllerFactoryTests(unittest.TestCase):
    @patch("OS.OSControllerFactory.platform.system", return_value="Linux")
    def test_creates_linux_controller_on_linux(self, _system_mock):
        self.assertIsInstance(create_os_controller(), LinuxController)

    def test_windows_and_macos_are_not_implemented(self):
        for system_name, os_name in (("Windows", "Windows"), ("Darwin", "macOS")):
            with self.subTest(system_name=system_name):
                with patch(
                    "OS.OSControllerFactory.platform.system",
                    return_value=system_name,
                ):
                    with self.assertRaisesRegex(
                        NotImplementedError, f"{os_name} OS controller"
                    ):
                        create_os_controller()


if __name__ == "__main__":
    unittest.main()
