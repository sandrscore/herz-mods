#!/usr/bin/env python3
"""Make index.json, the file HERZ reads, from the entries in mods/."""
import json

import entries


def main():
    mods = []
    for path in sorted((entries.ROOT / "mods").glob("*.json")):
        entry = json.loads(path.read_text(encoding="utf-8"))
        entries.check_entry(entry, path.stem)
        mods.append(entry)
    mods.sort(key=lambda e: e["name"].casefold())
    text = json.dumps({"format": 1, "mods": mods}, indent=1, ensure_ascii=False) + "\n"
    (entries.ROOT / "index.json").write_text(text, encoding="utf-8")
    print(f"{len(mods)} mods")


if __name__ == "__main__":
    main()
