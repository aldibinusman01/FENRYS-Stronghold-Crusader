"""Resolve Android SDK/NDK host tools without assuming Windows."""
import platform
import sys
from pathlib import Path


def host_tag(system=None, machine=None):
    system = (system or platform.system()).lower()
    machine = (machine or platform.machine()).lower()
    if system == "windows":
        if machine not in ("amd64", "x86_64"):
            raise RuntimeError(f"Android NDK has no configured Windows host tools for {machine}")
        return "windows-x86_64"
    if system == "linux":
        if machine not in ("amd64", "x86_64"):
            raise RuntimeError(f"Android NDK host tools are not configured for Linux {machine}")
        return "linux-x86_64"
    if system == "darwin":
        if machine in ("arm64", "aarch64"):
            return "darwin-arm64"
        if machine in ("amd64", "x86_64"):
            return "darwin-x86_64"
    raise RuntimeError(f"Unsupported Android build host: {system} {machine}")


def is_windows(system=None):
    return (system or platform.system()).lower() == "windows"


def default_sdk_path(home=None, system=None):
    home = Path(home) if home is not None else Path.home()
    if is_windows(system):
        return home / "AppData/Local/Android/Sdk"
    return home / "Android/Sdk"


def ndk_toolchain(ndk, system=None, machine=None):
    return Path(ndk) / "toolchains/llvm/prebuilt" / host_tag(system, machine)


def tool_path(directory, name, windows_suffix=".exe", system=None):
    suffix = windows_suffix if is_windows(system) else ""
    return Path(directory) / (name + suffix)
