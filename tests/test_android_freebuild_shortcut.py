"""Source contract for the Android F1 Free Build shortcut."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "android/app/src/org/stronghold/port/ControlLayout.java"
GAME = ROOT / "android/app/src/org/stronghold/port/GameActivity.java"


def main():
    source = SOURCE.read_text(encoding="utf-8")
    assert '"f1"' in source
    assert '"Free Build · F1"' in source
    assert 'case "f1": return 0x3b;' in source
    assert '"f1".equals(id)' in source
    assert '"fenrys".equals(id)) return SCREEN' in source
    game = GAME.read_text(encoding="utf-8")
    assert '"fenrys"' in source
    assert '"FENRYS"' in source
    assert '"fenrys".equals(id)) return !GameFiles.original(edition);' in game
    assert 'case "fenrys": showFenrysMenu(); break;' in game
    assert "private void showFenrysMenu()" in game
    assert '"Aktifkan Free Build (F1)"' in game
    assert "Cheat sumber daya dan perubahan engine belum tersedia" in game
    print("F1 Free Build and FENRYS quick menu source contract: PASS")


if __name__ == "__main__":
    main()
