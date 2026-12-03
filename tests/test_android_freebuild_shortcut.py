"""Source contract for the Android F1 Free Build shortcut."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "android/app/src/org/stronghold/port/ControlLayout.java"


def main():
    source = SOURCE.read_text(encoding="utf-8")
    assert '"f1"' in source
    assert '"Free Build · F1"' in source
    assert 'case "f1": return 0x3b;' in source
    assert '"f1".equals(id)) return SCREEN' in source
    print("F1 Free Build shortcut is present and visible by default: PASS")


if __name__ == "__main__":
    main()
