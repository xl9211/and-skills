"""Copy the canonical AND text into both standalone packages, or check for drift."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "methodology/methodology.md"
PACKAGES = ("and-init", "and-upgrade")


def upgrade_guide(content):
    """Keep the short upgrade path available without loading the full manual."""
    start, end = b'<a id="upgrade"></a>', b'<a id="roles"></a>'
    if content.count(start) != 1 or content.count(end) != 1 or content.index(start) >= content.index(end):
        raise SystemExit("Missing or misplaced upgrade section")
    return content[content.index(start):content.index(end)].rstrip() + b"\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on drift without writing")
    args = parser.parse_args()
    content = SOURCE.read_bytes()
    if not content.strip():
        raise SystemExit("Empty methodology")
    guides = {"methodology.md": content, "changes.md": upgrade_guide(content)}
    copies = {ROOT / "skills" / name / "references" / filename: data
              for name in PACKAGES for filename, data in guides.items()}
    for dest in copies:
        if dest.resolve() != dest or dest.is_symlink():
            raise SystemExit(f"Refusing linked destination: {dest}")
    stale = [p for p, data in copies.items() if not p.is_file() or p.read_bytes() != data]
    if args.check and stale:
        raise SystemExit("Out of sync: " + ", ".join(str(p.relative_to(ROOT)) for p in stale))
    for dest in stale:
        dest.write_bytes(copies[dest])
    print(f"OK: {len(copies)} copies, {len(stale)} updated")


if __name__ == "__main__":
    main()
