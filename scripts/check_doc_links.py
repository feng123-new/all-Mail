"""Verify relative links in maintained public Markdown files."""

import posixpath
import subprocess
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

from packready.readers import markdown

ROOT_DOCS = {"README.md", "CONTRIBUTING.md", "SECURITY.md", "SUPPORT.md"}


def broken_links(source, content, targets):
    for ref in markdown(content):
        url = urlsplit(ref.target)
        if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
            continue
        target = posixpath.normpath(posixpath.join(source.parent.as_posix(), unquote(url.path)))
        if target not in targets:
            yield f"{source}:{ref.line}: missing {target}"


def main():
    root = Path(__file__).resolve().parents[1]
    names = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode("utf-8")
    files = {name for name in names.split("\0") if name and (root / name).is_file()}
    targets = files | {p.as_posix() for name in files for p in PurePosixPath(name).parents}
    sources = sorted(name for name in files if name in ROOT_DOCS
                     or (name.startswith("docs/") and name.endswith(".md")))
    errors = [
        error
        for name in sources
        for error in broken_links(PurePosixPath(name), (root / name).read_text(encoding="utf-8"), targets)
    ]
    for error in errors:
        print(error)
    print(f"Checked {len(sources)} Markdown files, {len(errors)} broken links")
    return int(bool(errors) or not sources)


if __name__ == "__main__":
    raise SystemExit(main())
