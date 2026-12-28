"""Check the distributable folder, offline, with Python 3.9+."""
import re
import tempfile
from pathlib import Path
from shutil import copytree

ROOT = Path(__file__).resolve().parents[1]
NAME = "and-plan"
SOURCE = ROOT / "skills" / NAME
EXPECTED = {"SKILL.md", "LICENSE.txt", "agents/openai.yaml", "references/interview.md",
            "references/methodology.md"}


def check(ok, message):
    if not ok:
        raise SystemExit(message)


def check_links(file, root):
    source = file.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)]+)\)", source):
        if target.startswith("https://"):
            continue
        path, _, anchor = target.partition("#")
        dest = (file.parent / path).resolve() if path else file
        check(dest.is_relative_to(root) and dest.is_file(), f"Broken link in {file}: {target}")
        if anchor:
            check(f'id="{anchor}"' in dest.read_text(encoding="utf-8"),
                  f"Missing anchor in {file}: {target}")


def main():
    readme = ROOT / "README.md"
    check_links(readme, ROOT)
    usage = readme.read_text(encoding="utf-8")
    check(f"${NAME}" in usage, "Missing invocation example")
    check(not any(f.is_symlink() for f in SOURCE.rglob("*")), "Symlink in skill")
    with tempfile.TemporaryDirectory() as tmp:
        package = copytree(SOURCE, Path(tmp) / NAME).resolve()
        files = {f.relative_to(package).as_posix() for f in package.rglob("*") if f.is_file()}
        check(files == EXPECTED, f"Unexpected package differences: {files ^ EXPECTED}")
        check((package / "LICENSE.txt").read_bytes() == (ROOT / "LICENSE").read_bytes(),
              "License mismatch")
        for name in files:
            file = package / name
            text = file.read_text(encoding="utf-8")
            check(not re.search(r"(/Users/|/private/tmp/|/home/|BEGIN .*PRIVATE KEY)", text),
                  f"Local reference or secret in {name}")
            if file.suffix == ".md":
                check_links(file, package)
        entry = (package / "SKILL.md").read_text(encoding="utf-8")
        header = entry.split("---\n", 2)[1]
        check(f"name: {NAME}\n" in header and "description: " in header, "Invalid entry")
        check(all(f"]({p})" in entry for p in files if p.startswith("references/")),
              "Reference missing from entry")
        check("$" + NAME in (package / "agents/openai.yaml").read_text(encoding="utf-8"),
              "Invalid invocation")
        version = re.search(r'^  version: "([^"]+)"$', header, re.MULTILINE)
        check(version, "Missing version")
        for ref in ("main", "v" + version.group(1)):
            url = f"https://github.com/xl9211/and-skills/tree/{ref}/skills/{NAME}"
            check(url in usage, f"Missing install URL for {ref}")
        print(f"OK: {NAME} is self-contained ({len(files)} files)")


if __name__ == "__main__":
    main()
