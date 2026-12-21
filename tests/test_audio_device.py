import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import AudioDevice
from SettingsController import SettingsController


class AudioDeviceTests(unittest.TestCase):
    def setUp(self):
        self.previous_invalid_names = (
            AudioDevice.AudioDevice.INVALID_AUDIO_DEVICE_NAMES
        )

    def tearDown(self):
        AudioDevice.AudioDevice.INVALID_AUDIO_DEVICE_NAMES = (
            self.previous_invalid_names
        )

    def test_reload_invalid_names_updates_device_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            settings_file = Path(directory) / "settings.json"
            settings_file.write_text(
                json.dumps(
                    {"invalid_audio_devices": ["invalid-device", "another-device"]}
                ),
                encoding="utf-8",
            )

            settings_controller = SettingsController(str(settings_file))
            with patch.object(
                AudioDevice.SettingsController,
                "SettingsController",
                return_value=settings_controller,
            ):
                AudioDevice.AudioDevice.reload_invalid_names()

            device = AudioDevice.AudioDevice(
                number=1,
                name="invalid-device",
                module_name="module",
                info="info",
                status="RUNNING",
            )

            self.assertFalse(device.is_valid())
            self.assertTrue(device.is_running())

    def test_reload_invalid_names_rejects_non_list_value(self):
        settings_controller = SettingsController("settings.json")
        settings_controller.config["invalid_audio_devices"] = "invalid-device"

        with patch.object(
            AudioDevice.SettingsController,
            "SettingsController",
            return_value=settings_controller,
        ):
            with self.assertRaisesRegex(
                ValueError,
                "invalid_audio_devices must be a list",
            ):
                AudioDevice.AudioDevice.reload_invalid_names()

    def test_reload_invalid_names_rejects_non_string_entries(self):
        settings_controller = SettingsController("settings.json")
        settings_controller.config["invalid_audio_devices"] = ["valid", 123]

        with patch.object(
            AudioDevice.SettingsController,
            "SettingsController",
            return_value=settings_controller,
        ):
            with self.assertRaisesRegex(
                ValueError,
                "must contain only device name strings",
            ):
                AudioDevice.AudioDevice.reload_invalid_names()

    def test_updating_setting_does_not_refresh_invalid_names(self):
        with tempfile.TemporaryDirectory() as directory:
            settings_file = Path(directory) / "settings.json"
            settings_file.write_text(
                json.dumps({"invalid_audio_devices": []}),
                encoding="utf-8",
            )
            settings_controller = SettingsController(str(settings_file))
            names_before_update = (
                AudioDevice.AudioDevice.INVALID_AUDIO_DEVICE_NAMES
            )

            settings_controller.update_setting(
                ["invalid_audio_devices"],
                ["updated-device"],
            )

            self.assertEqual(
                AudioDevice.AudioDevice.INVALID_AUDIO_DEVICE_NAMES,
                names_before_update,
            )
