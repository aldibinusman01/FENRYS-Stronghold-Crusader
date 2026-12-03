"""Test the read-only Android build preflight checks without proprietary game files."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import check_android_build


class AndroidPreflightTests(unittest.TestCase):
    def test_missing_private_config_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            problems = check_android_build.check_inputs(Path(directory))
        self.assertEqual(problems[0][0], "port.json")
        self.assertIn("port.example.json", problems[0][1])

    def test_all_original_inputs_are_hash_checked(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "game").mkdir()
            (root / "stronghold").mkdir()
            inputs = {}
            for module, filename in check_android_build.MODULES.items():
                folder = root / ("stronghold" if module == "stronghold" else "game")
                payload = ("test-original-" + module).encode()
                (folder / filename).write_bytes(payload)
                inputs[filename] = hashlib.sha256(payload).hexdigest()
            (root / "config").mkdir()
            (root / "config/inputs.json").write_text(json.dumps(inputs))
            config = {
                "game_directory": "game",
                "editions": {"stronghold": {
                    "executable": check_android_build.MODULES["stronghold"],
                    "game_directory": "stronghold"
                }}
            }
            (root / "port.json").write_text(json.dumps(config))
            self.assertEqual(check_android_build.check_inputs(root), [])
            (root / "game" / check_android_build.MODULES["mss"]).write_bytes(b"changed")
            problems = check_android_build.check_inputs(root)
            self.assertEqual([item[0] for item in problems], [check_android_build.MODULES["mss"]])
            self.assertIn("SHA-256 mismatch", problems[0][1])

    def test_crusader_only_inputs_do_not_require_original_stronghold(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "game").mkdir()
            (root / "config").mkdir()
            expected = {}
            for module in ("game", "classic", "mss", "bink"):
                filename = check_android_build.MODULES[module]
                payload = ("original-" + module).encode()
                (root / "game" / filename).write_bytes(payload)
                expected[filename] = hashlib.sha256(payload).hexdigest()
            (root / "config/inputs.json").write_text(json.dumps(expected))
            (root / "port.json").write_text(json.dumps({"game_directory": "game"}))
            self.assertEqual(check_android_build.check_inputs(root, crusader_only=True), [])
            self.assertEqual(check_android_build.check_inputs(root, crusader_only=False)[0][0], "Stronghold.exe")

    def test_missing_toolchain_is_reported_not_raised(self):
        with patch.dict("os.environ", {}, clear=True), patch.object(
                check_android_build.android_host, "default_sdk_path", return_value=Path("/missing-sdk")):
            problems = check_android_build.check_tools()
        labels = {label for label, _ in problems}
        self.assertIn("Android SDK platform 36", labels)
        self.assertIn("Android NDK 27.2.12479018", labels)
        self.assertIn("JDK (JAVA_HOME)", labels)


if __name__ == "__main__":
    unittest.main()
