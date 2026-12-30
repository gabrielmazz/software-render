"""Create the source submission without local caches, environments or executables."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
target = root / "dist" / "vertice-fontes.zip"
target.parent.mkdir(exist_ok=True)
files = [
    root / name
    for name in (
        "README.md",
        "LICENSE",
        "Makefile",
        "MANIFEST.in",
        "pyproject.toml",
        "uv.lock",
    )
]
for folder in ("src/renderer", "tests", "tools", "docs"):
    files.extend(
        p
        for p in (root / folder).rglob("*")
        if p.suffix
        in {
            ".py",
            ".js",
            ".css",
            ".html",
            ".svg",
            ".json",
            ".md",
            ".png",
            ".jsonl",
            ".pdf",
            ".xlsx",
        }
    )
with ZipFile(target, "w", ZIP_DEFLATED) as archive:
    for file in sorted(files):
        archive.write(file, file.relative_to(root))
with ZipFile(target) as archive:
    assert not archive.testzip()
    assert "src/renderer/__main__.py" in archive.namelist()
print(target)
