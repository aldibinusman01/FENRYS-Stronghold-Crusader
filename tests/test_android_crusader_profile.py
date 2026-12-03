"""Guard the Crusader-only Android profile against regressions."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
build = (ROOT / "tools/build_apk.py").read_text(encoding="utf-8")
native = (ROOT / "tools/android_native_payload.py").read_text(encoding="utf-8")
game_files = (ROOT / "android/app/src/org/stronghold/port/GameFiles.java").read_text(encoding="utf-8")
launcher = (ROOT / "android/app/src/org/stronghold/port/LauncherActivity.java").read_text(encoding="utf-8")

assert 'editions = ("extreme", "classic") if args.crusader_only' in build
assert '"--crusader-only"' in build
# The APK profile must package both Crusader libraries plus the shared library,
# while the default full profile retains the original Stronghold library.
assert 'common_code.ENGINES = ("game", "classic")' in build
assert 'android_native_payload.GAMES = ("libstronghold.so", "libstronghold_classic.so", common_code.LIBRARY)' in build
assert 'shared = native / common_code.LIBRARY' in build
assert '("extreme", "classic", "stronghold")' in build
assert "GAMES = ('libstronghold.so', 'libstronghold_classic.so', 'libstronghold_sh.so', COMMON_LIBRARY)" in native
assert 'CRUSADER_EDITIONS = {"classic", "extreme"}' in game_files
assert "boolean completeCrusader() { return problems[0] == null && problems[1] == null; }" in game_files
assert "GameFiles.CRUSADER_EDITIONS" in launcher
assert "result.completeCrusader()" in launcher
assert 'Обе игры Crusader найдены и проверены.' in launcher
print("Crusader-only build and launcher profile: PASS")
