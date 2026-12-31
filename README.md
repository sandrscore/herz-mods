# Mods for HERZ

The list that **Extras → Mods → Discover mods** shows in [HERZ](https://github.com/sandrscore/herz-eva2), the unofficial PC port of *Shin Seiki Evangelion 2*.
HERZ needs version 0.9.6 or newer for it.

This repository only has the list. The mods themselves are wherever their authors keep them.

## Getting mods

Open **Extras → Mods → Discover mods** in the game, and choose one. Without that page: download the file of a mod, and put it into the mods folder
("Open the mods folder" shows it). If a mod comes in several files, they are the pieces of one archive and have to be put together first:

```sh
cat NAME.zip.1 NAME.zip.2 > NAME.zip              # Linux
copy /b NAME.zip.1 + NAME.zip.2 NAME.zip          # Windows
```

## Adding your mod

1. Make it as described in [MODS.md](https://github.com/sandrscore/herz-eva2/blob/master/notes/MODS.md), and pack it with `tools/pack_mod.py --disc`.
2. Put the archive where it can stay, with a direct https link that needs no account. A release of a GitHub repository of yours is best. One file there may
   have up to 2 GiB. `pack_mod.py --parts` cuts larger archives.
3. Write its entry. This looks at the archive and does most of it:

   ```sh
   python3 tools/add.py my-mod-1.0.0.zip https://github.com/me/my-mod/releases/download/v1.0.0/my-mod-1.0.0.zip
   ```

   With several pieces, give the whole archive and then the links in their order.
4. Open a pull request with the new or changed file in `mods/`. A check downloads the mod and looks at it, and a person reads it before it is added.

For a new version do the same again. Players see "Update" beside the mod. Do not exchange the file behind a link: HERZ only accepts the one with the
listed SHA-256.

## Rules

- **No files of the game.** Changes to files of the disc have to be patches, which `pack_mod.py --disc` makes. No disc images, no complete game files,
  no music or movies from the game.
- Only what you made or may share. Name others whose work is in it in the description or in a text file in the archive.
- No code or programs. HERZ does not run any from mods.
- Nothing sexual, hateful or illegal.
- Say what it does in the description. The menu shows two lines of about 50 letters.

A mod that breaks these is removed. If something of yours is here without your permission, open an issue.

## An entry

`mods/ID.json`:

```json
{
  "id": "my-mod",
  "name": "My mod",
  "version": "1.0.0",
  "author": "Me",
  "description": "Two lines are shown in the menu.",
  "page": "https://github.com/me/my-mod",
  "format": 2,
  "size": 1234,
  "sha256": "...",
  "files": [{"url": "https://github.com/me/my-mod/releases/download/v1.0.0/my-mod-1.0.0.zip", "size": 1234}]
}
```

All but `page` and `files` is as in the mod's own `mod.json`. After a pull request is merged, `index.json` is made from all entries. That is the file HERZ reads.

HERZ is not connected to or approved by the makers of the game.
