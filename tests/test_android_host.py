"""Unit tests for Android SDK/NDK host tool resolution."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import android_host


class AndroidHostTests(unittest.TestCase):
    def test_ndk_host_tags(self):
        self.assertEqual(android_host.host_tag("Windows", "AMD64"), "windows-x86_64")
        self.assertEqual(android_host.host_tag("Linux", "x86_64"), "linux-x86_64")
        self.assertEqual(android_host.host_tag("Darwin", "x86_64"), "darwin-x86_64")
        self.assertEqual(android_host.host_tag("Darwin", "arm64"), "darwin-arm64")
        with self.assertRaisesRegex(RuntimeError, "not configured"):
            android_host.host_tag("Linux", "aarch64")

    def test_sdk_defaults_follow_host(self):
        home = Path("/home/codespace")
        self.assertEqual(android_host.default_sdk_path(home, "Linux"), home / "Android/Sdk")
        self.assertEqual(android_host.default_sdk_path(home, "Darwin"), home / "Android/Sdk")
        self.assertEqual(android_host.default_sdk_path(home, "Windows"), home / "AppData/Local/Android/Sdk")

    def test_ndk_toolchain_directory(self):
        ndk = Path("/opt/android-ndk")
        self.assertEqual(android_host.ndk_toolchain(ndk, "Linux", "x86_64"),
                         ndk / "toolchains/llvm/prebuilt/linux-x86_64")

    def test_executable_names_follow_host(self):
        directory = Path("/sdk/build-tools")
        self.assertEqual(android_host.tool_path(directory, "aapt2", system="Linux"), directory / "aapt2")
        self.assertEqual(android_host.tool_path(directory, "aapt2", system="Windows"), directory / "aapt2.exe")
        self.assertEqual(android_host.tool_path(directory, "d8", ".bat", "Windows"), directory / "d8.bat")
        self.assertEqual(android_host.tool_path(directory, "d8", ".bat", "Linux"), directory / "d8")


if __name__ == "__main__":
    unittest.main()
