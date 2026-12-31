"""What an entry in mods/ and the archive it describes have to be like. HERZ checks the same (native/desktop/discover.c)."""
import json
from pathlib import Path
import re
import struct
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SAME = ("id", "name", "version", "author", "description")      # as in mod.json
NEEDED = {*SAME, "format", "size", "sha256", "files"}
LONGEST = {"name": 60, "author": 60, "description": 300, "page": 300}
PROGRAM_FILES = {"mod.json", "textures.hd", "eva2.elf.patch", "eva2.strings", "eva2.runtime"}


class Wrong(Exception):
    pass


def need(good, what):
    if not good:
        raise Wrong(what)


def check_entry(entry, name):
    need(isinstance(entry, dict), "it has to be an object")
    need(not (NEEDED - entry.keys()), f"missing: {', '.join(sorted(NEEDED - entry.keys()))}")
    need(not (entry.keys() - NEEDED - {"page", "translation"}), f"not known: {', '.join(sorted(entry.keys() - NEEDED - {'page', 'translation'}))}")
    for key in (*SAME, "sha256", *(["page"] if "page" in entry else [])):
        need(isinstance(entry[key], str) and entry[key].strip(), f"{key} has to be a text")
        need(entry[key].isprintable(), f"{key} has to be one line")
        need(len(entry[key]) <= LONGEST.get(key, 64), f"{key} is too long")
    need(re.fullmatch(r"[a-z0-9][a-z0-9-]{1,47}", entry["id"]), "id: small letters, digits and -, up to 48")
    need(name == entry["id"], f"the file has to be mods/{entry['id']}.json")
    need(re.fullmatch(r"[0-9]{1,5}\.[0-9]{1,5}\.[0-9]{1,5}", entry["version"]), "version: three numbers, as 1.0.0")
    need(re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]), "sha256: 64 small hexadecimal digits")
    need("page" not in entry or entry["page"].startswith("https://"), "page: only https")
    need(type(entry["format"]) is int and entry["format"] > 0, "format has to be a number")
    need(isinstance(entry["files"], list) and 0 < len(entry["files"]) <= 16, "files: 1 to 16")
    for file in entry["files"]:
        need(isinstance(file, dict) and file.keys() == {"url", "size"}, "each file has url and size")
        need(isinstance(file["url"], str) and re.fullmatch(r"https://[!-~]{4,900}", file["url"]) and "\\" not in file["url"] and '"' not in file["url"],
             "url: only https, without spaces")
        need(type(file["size"]) is int and file["size"] > 0, "size of a file")
    need(entry["size"] == sum(f["size"] for f in entry["files"]), "size has to be that of all files together")


def original_problem(name, data):
    """Files of the disc have to be patches"""
    if name.startswith("disc/"):
        need(name.endswith(".patch"), f"{name} is a whole file of the disc. Pack the mod with pack_mod.py --disc")
        need(data[:8] == b"E2DISC1\0", f"{name} is no patch")
    old = {"eva2.elf.patch": b"E2PATCH1", "eva2.strings": b"E2TEXT1\0", "textures.hd": b"EVA2HD03"}.get(name)
    need(not old or data[:8] != old, f"{name} has an old format with parts of the game. Build it again with the tools of HERZ")


def check_archive(file, entry=None):
    """`file` is open for reading. The mod.json in it"""
    try:
        with zipfile.ZipFile(file) as z:
            names = [i for i in z.infolist() if not i.is_dir()]
            infos = [i.filename for i in names if i.filename.lower().split("/")[-1] == "mod.json" and i.filename.count("/") < 2]
            need(len(infos) == 1, "the archive needs one mod.json, at the top or in its only folder")
            inside = infos[0][:-len("mod.json")]
            need(z.getinfo(infos[0]).file_size < 1 << 20, "mod.json is too large")
            info = json.loads(z.read(infos[0]).decode("utf-8-sig"))
            need(isinstance(info, dict), "mod.json has to be an object")
            for i in names:
                need(not i.flag_bits & 1 and i.compress_type in (0, 8), f"{i.filename}: only deflate or no compression, and no password")
                need(".." not in i.filename.split("/") and "\\" not in i.filename and not i.filename.startswith("/"), f"{i.filename} leads out of the archive")
                short = i.filename.removeprefix(inside).lower()
                need(short in PROGRAM_FILES or short.startswith("disc/") or short.endswith((".md", ".txt")) or "/" not in short and "." not in short,
                     f"{i.filename} is nothing HERZ uses")
                with z.open(i) as f:
                    original_problem(short, f.read(8))
    except (zipfile.BadZipFile, ValueError, struct.error, EOFError, NotImplementedError) as error:
        raise Wrong(f"the archive cannot be read: {error}") from error
    if entry:
        for key in (*SAME, "format"):
            need(info.get(key) == entry[key], f"{key} is not that of the mod.json in the archive: {info.get(key)!r}")
    return info
