"""Check private game inputs and Android build tools before starting a long build."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import android_host

MODULES = {"game": "Stronghold_Crusader_Extreme.exe", "classic": "Stronghold Crusader.exe",
           "stronghold": "Stronghold.exe", "mss": "Mss32.dll", "bink": "binkw32.dll"}


def game_directory(config, module):
    for edition in config.get("editions", {}).values():
        if edition.get("executable") == MODULES[module] and edition.get("game_directory"):
            return edition["game_directory"]
    return config["game_directory"]


def check_inputs(root=ROOT, crusader_only=False):
    selected = ("game", "classic", "mss", "bink") if crusader_only else tuple(MODULES)
    config_path = root / "port.json"
    config = json.loads(config_path.read_text(encoding="utf-8")) if config_path.is_file() else None
    staged = root / "generated/input"
    if config is None and not all((staged / MODULES[module]).is_file() for module in selected):
        return [("port.json", "missing; copy port.example.json and set your private game folders")]
    expected = json.loads((root / "config/inputs.json").read_text(encoding="utf-8"))
    missing = []
    for module in selected:
        filename = MODULES[module]
        generated = root / "generated/input" / filename
        source = generated if generated.is_file() else root / game_directory(config, module) / filename
        if not source.is_file():
            missing.append((filename, f"not found (checked {source})"))
            continue
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if digest != expected[filename]:
            missing.append((filename, f"SHA-256 mismatch at {source}; use an unmodified original game file"))
    return missing


def check_tools():
    problems = []
    sdk = Path(os.environ.get("ANDROID_SDK") or os.environ.get("ANDROID_HOME") or
               os.environ.get("ANDROID_SDK_ROOT") or android_host.default_sdk_path())
    ndk = Path(os.environ.get("ANDROID_NDK") or sdk / "ndk/27.2.12479018")
    java = Path(os.environ.get("JAVA_HOME", ""))
    required = [
        (sdk / "platforms/android-36/android.jar", "Android SDK platform 36"),
        (android_host.tool_path(sdk / "build-tools/36.1.0", "aapt2"), "Android build-tools 36.1.0"),
        (android_host.tool_path(sdk / "build-tools/36.1.0", "d8", ".bat"), "Android D8"),
        (android_host.tool_path(sdk / "build-tools/36.1.0", "zipalign"), "Android zipalign"),
        (android_host.tool_path(sdk / "build-tools/36.1.0", "apksigner", ".bat"), "Android apksigner"),
        (android_host.tool_path(android_host.ndk_toolchain(ndk) / "bin", "clang"), "Android NDK 27.2.12479018"),
        (android_host.tool_path(android_host.ndk_toolchain(ndk) / "bin", "llvm-strip"), "NDK LLVM utilities"),
        (android_host.tool_path(sdk / "cmake/3.22.1/bin", "cmake"), "CMake 3.22.1"),
        (android_host.tool_path(sdk / "cmake/3.22.1/bin", "ninja"), "Ninja"),
        (android_host.tool_path(java / "bin", "javac"), "JDK (JAVA_HOME)"),
        (android_host.tool_path(java / "bin", "keytool"), "JDK keytool"),
    ]
    for path, label in required:
        if not path.is_file():
            problems.append((label, f"missing: {path}"))
    if shutil.which("xz") is None and not os.environ.get("XZ"):
        problems.append(("XZ Utils 5.4+", "xz is not on PATH and XZ is not set"))
    return problems


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crusader-only", action="store_true",
                        help="check Classic and Extreme inputs; Stronghold HD is not required")
    args = parser.parse_args()
    print("Checking private original game inputs...")
    inputs = check_inputs(crusader_only=args.crusader_only)
    print("Checking Android build tools...")
    tools = check_tools()
    if not inputs and not tools:
        print("Preflight passed. The source checks are ready; a full native build can now be attempted.")
        return 0
    for label, detail in inputs:
        print(f"[INPUT] {label}: {detail}")
    for label, detail in tools:
        print(f"[TOOL]  {label}: {detail}")
    print("\nFix the items above, then run this check again. This script does not copy, modify, or upload game files.")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
