#!/usr/bin/env python3
"""Write mods/ID.json for an archive on this computer that can be downloaded at the given address. If it was cut into pieces, give the addresses in
their order, and have the pieces beside the archive as ARCHIVE.1 and so on."""
import argparse
import hashlib
import json
from pathlib import Path

import entries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("url", nargs="+")
    parser.add_argument("--page", help="web page about the mod")
    args = parser.parse_args()
    pieces = [args.archive] if len(args.url) == 1 else [args.archive.with_name(f"{args.archive.name}.{i + 1}") for i in range(len(args.url))]
    with args.archive.open("rb") as f:
        info = entries.check_archive(f)
        f.seek(0)
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    entry = {key: info.get(key) for key in entries.SAME}
    if args.page:
        entry["page"] = args.page
    entry |= {"format": info.get("format"), "size": args.archive.stat().st_size, "sha256": digest,
              "files": [{"url": url, "size": piece.stat().st_size} for url, piece in zip(args.url, pieces)]}
    entries.check_entry(entry, entry["id"])
    target = entries.ROOT / "mods" / f"{entry['id']}.json"
    target.write_text(json.dumps(entry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(target)


if __name__ == "__main__":
    try:
        main()
    except (entries.Wrong, OSError) as error:
        raise SystemExit(f"error: {error}")
