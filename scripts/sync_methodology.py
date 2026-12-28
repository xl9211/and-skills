"""Copy the canonical AND text into both standalone packages, or check for drift."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "methodology/methodology.md"
COPIES = [ROOT / "skills" / name / "references/methodology.md"
          for name in ("and-init", "and-upgrade")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on drift without writing")
    args = parser.parse_args()
    content = SOURCE.read_bytes()
    if not content.strip():
        raise SystemExit("Empty methodology")
    for dest in COPIES:
        if dest.resolve() != dest or dest.is_symlink():
            raise SystemExit(f"Refusing linked destination: {dest}")
    stale = [p for p in COPIES if not p.is_file() or p.read_bytes() != content]
    if args.check and stale:
        raise SystemExit("Out of sync: " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
    for dest in stale:
        dest.write_bytes(content)
    print(f"OK: {len(COPIES)} copies, {len(stale)} updated")


if __name__ == "__main__":
    main()
