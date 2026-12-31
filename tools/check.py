#!/usr/bin/env python3
"""Check entries, all of them or those of the given files. With --download it also gets the archives and looks into them. Nothing in them is run."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import urllib.request

import entries


def download(entry, out):
    digest = hashlib.sha256()
    for file in entry["files"]:
        request = urllib.request.Request(file["url"], headers={"User-Agent": "herz-mods-check"})
        with urllib.request.urlopen(request, timeout=60) as answer:
            entries.need(answer.url.startswith("https://"), f"{file['url']} leads to an address without https")
            left = file["size"]
            while block := answer.read(min(1 << 20, left + 1)):
                left -= len(block)
                entries.need(left >= 0, f"{file['url']} is larger than listed")
                digest.update(block)
                out.write(block)
            entries.need(left == 0, f"{file['url']} is smaller than listed")
    entries.need(digest.hexdigest() == entry["sha256"], f"the SHA-256 is {digest.hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="*")
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    bad = 0
    for path in args.files or sorted((entries.ROOT / "mods").iterdir()):
        try:
            entries.need(path.suffix == ".json" and path.resolve().parent == entries.ROOT / "mods", "only mods/ID.json belongs here")
            entry = json.loads(path.read_text(encoding="utf-8"))
            entries.check_entry(entry, path.stem)
            if args.download:
                with tempfile.TemporaryFile() as archive:
                    download(entry, archive)
                    archive.seek(0)
                    entries.check_archive(archive, entry)
            print(f"{path.name}: good")
        except (entries.Wrong, OSError, ValueError) as error:
            bad += 1
            print(f"{path.name}: {error}")
    raise SystemExit(bad > 0)


if __name__ == "__main__":
    main()
