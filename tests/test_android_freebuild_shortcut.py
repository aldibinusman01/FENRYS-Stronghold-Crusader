"""Source contract for the Android F1 Free Build shortcut and FENRYS menu."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "android/app/src/org/stronghold/port/ControlLayout.java"
GAME = ROOT / "android/app/src/org/stronghold/port/GameActivity.java"


def string_array(source, name):
    match = re.search(
        rf'static final String\[\] {name} = \{{(.*?)\}};',
        source,
        re.DOTALL,
    )
    assert match, f"{name} array is missing"
    return re.findall(r'"([^"]*)"', match.group(1))


def main():
    source = SOURCE.read_text(encoding="utf-8")
    ids = string_array(source, "IDS")
    labels = string_array(source, "LABELS")
    assert len(ids) == len(labels), "Control IDs and labels must stay aligned"
    assert ids.count("fenrys") == 1
    assert labels[ids.index("fenrys")] == "FENRYS"
    assert '"Free Build · F1"' in source
    assert 'case "f1": return 0x3b;' in source
    assert '"f1".equals(id)' in source
    assert '"fenrys".equals(id)) return SCREEN' in source

    game = GAME.read_text(encoding="utf-8")
    assert '"fenrys".equals(id)) return !GameFiles.original(edition);' in game
    assert 'case "fenrys": showFenrysMenu(); break;' in game
    assert "private void showFenrysMenu()" in game
    assert '"Aktifkan Free Build (F1)"' in game
    assert '"Pengaturan UCP"' in game
    assert "UcpOptions.show(this, edition, true, () -> launchEdition(edition))" in game
    assert "pengaturan patch UCP" in game
    assert "Perubahan UCP memerlukan mulai ulang game" in game
    assert "Cheat sumber daya khusus belum tersedia" in game
    print("F1 Free Build and FENRYS quick menu source contract: PASS")


if __name__ == "__main__":
    main()
