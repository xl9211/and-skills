"""Check both standalone packages and their shared source offline with Python 3.9+."""
import re
import tempfile
from pathlib import Path
from shutil import copytree

ROOT = Path(__file__).resolve().parents[1]
GUIDES = {"and-init": "initialization.md", "and-upgrade": "upgrade.md"}
COMMON = {"SKILL.md", "LICENSE.txt", "agents/openai.yaml",
          "references/interview.md", "references/methodology.md", "references/changes.md"}
REPOSITORY = "https://github.com/xl9211/and-skills"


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


def check_changes(package, version):
    refs = package / "references"
    source = (refs / "methodology.md").read_bytes()
    guide = (refs / "changes.md").read_bytes()
    start, end = b'<a id="upgrade"></a>', b'<a id="roles"></a>'
    check(guide.startswith(start) and guide.rstrip() + b"\n\n" + end in source,
          f"Upgrade guide out of sync: {package.name}")
    table = guide.decode().partition('<a id="changes"></a>')[2]
    rows = [line.strip("|").split("|") for line in table.splitlines() if line.startswith("|")]
    check(len(rows) >= 3, "Missing version change list")
    previous = "3.0.0"
    for row in rows[2:]:
        check(len(row) == 4 and all(cell.strip() for cell in row), f"Incomplete change: {row}")
        before, after = (cell.strip() for cell in row[:2])
        check(before == previous and re.fullmatch(r"\d+\.\d+\.\d+", after)
              and tuple(map(int, before.split("."))) < tuple(map(int, after.split("."))),
              f"Broken version chain: {before} -> {after}")
        previous = after
    check(previous == version, f"Change list ends at {previous}, expected {version}")


def check_package(name, guide, version, readme):
    source = ROOT / "skills" / name
    check(not source.is_symlink() and not any(f.is_symlink() for f in source.rglob("*")),
          f"Symlink in {name}")
    with tempfile.TemporaryDirectory() as tmp:
        package = copytree(source, Path(tmp) / name).resolve()
        files = {f.relative_to(package).as_posix() for f in package.rglob("*") if f.is_file()}
        expected = COMMON | {"references/" + guide}
        check(files == expected, f"{name} package differences: {files ^ expected}")
        check_changes(package, version)
        for dest, original in (("LICENSE.txt", "LICENSE"),
                               ("references/methodology.md", "methodology/methodology.md")):
            check((package / dest).read_bytes() == (ROOT / original).read_bytes(),
                  f"{name}: {dest} differs from {original}")
        for filename in files:
            file = package / filename
            text = file.read_text(encoding="utf-8")
            check(not re.search(r"(/Users/|/private/tmp/|/home/|BEGIN .*PRIVATE KEY)", text),
                  f"Local reference or secret in {name}/{filename}")
            check("and-plan" not in text, f"Legacy entry in {name}/{filename}")
            if file.suffix == ".md":
                check_links(file, package)
        entry = (package / "SKILL.md").read_text(encoding="utf-8")
        parts = entry.split("---\n", 2)
        check(len(parts) == 3 and not parts[0], f"Missing frontmatter: {name}")
        header = parts[1].splitlines()
        check(f"name: {name}" in header and any(x.startswith("description: ") for x in header),
              f"Invalid entry: {name}")
        check(f'  version: "{version}"' in header, f"Version mismatch: {name}")
        for ref in files:
            if ref.startswith("references/"):
                check(f"]({ref})" in entry, f"Missing reference in {name}: {ref}")
        ui = (package / "agents/openai.yaml").read_text(encoding="utf-8")
        check(f'display_name: "{name} · ' in ui and
              re.search(r'  default_prompt: "[^"\n]*\$' + name + r'\b', ui),
              f"Wrong interface name or invocation: {name}")
        check("$" + name in readme, f"Missing invocation example for {name}")
        for ref in ("main", "v" + version):
            url = f"{REPOSITORY}/tree/{ref}/skills/{name}"
            check(url in readme, f"Missing install URL: {url}")
        print(f"OK: {name} {version} is self-contained ({len(files)} files)")


def main():
    check(not (ROOT / "skills").is_symlink(), "Unexpected symlink for skills")
    names = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir() or p.is_symlink()}
    check(names == set(GUIDES), f"Unexpected skill directories: {names ^ set(GUIDES)}")
    for file in [ROOT / "README.md", *sorted((ROOT / "tests").rglob("*.md"))]:
        check_links(file, ROOT)
    method = ROOT / "methodology/methodology.md"
    check_links(method, method.parent)
    match = re.search(r"第 4 版 · AND Skills (\d+\.\d+\.\d+)", method.read_text(encoding="utf-8"))
    check(match, "Missing methodology edition or version")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for name, guide in GUIDES.items():
        check_package(name, guide, match.group(1), readme)


if __name__ == "__main__":
    main()
