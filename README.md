# Linux From Scratch — Archipelago Manual World

An [Archipelago Manual](https://github.com/ManualForArchipelago/Manual) world where **the book is the game**.

Every location is a section of the [Linux From Scratch 12.0](https://www.linuxfromscratch.org/lfs/view/12.0/) book.
You play the book for real: partition a disk, build a cross-toolchain, enter a chroot, compile ~80 packages,
write an fstab, compile a kernel, install GRUB, reboot. When you have actually done a section, you check it
off in the Manual client and receive the artifact you just built.

## How it plays

- **Items are the things you compile.** `Cross GCC Pass 1`, `Glibc`, `Bash`, `Coreutils`, `Linux Kernel`, `GRUB`, etc.
- **Progression items gate the book's logic.** You can't enter chroot until the temporary system is complete;
  you can't claim the kernel until fstab exists; region VI (BLFS) requires a bootable system.
- **Filler is the pain.** Locations without a milestone drop themed filler: *Coffee*, *Kernel Panics*,
  *Sudo Slip-ups*, *Segmentation Faults*, *Missing Dependencies*, plus auto-generated
  *Configure Errors and Compiler Warnings*.
- **Two victory conditions** (pick via the `goal` YAML option):
  - `11.3. Rebooting the System` — a bootable LFS system
  - `BLFS.7. A Daily Driver` — Xorg or Wayland + a desktop environment + browser

## World layout

| Region | Book coverage |
|---|---|
| I. Introduction | Ch 1 |
| II. Preparing for the Build | Ch 2–4 (partition, downloads, final prep) |
| III. Cross Toolchain and Temporary Tools | Part III intro + Ch 5–7 |
| IV. Building the LFS System | Ch 8–9 (~80 packages + system config) |
| V. Making the LFS System Bootable | Ch 10–11 |
| VI. Beyond LFS | BLFS-style graphical system |

## Files

- `manual_linuxfromscratch_tofpfl/` — the complete Manual world package (template code + `data/`)
- `build_data.py` — generator that produces all `data/*.json` from the book's TOC; edit and re-run to tweak

Data files: `game.json`, `items.json` (129 items), `locations.json` (169 locations),
`regions.json`, `events.json` (2 logic events), `categories.json`, `meta.json`.

## Building the .apworld

This is a standard Manual world, so it builds like any other:

1. Clone [ArchipelagoMW/Archipelago](https://github.com/ArchipelagoMW/Archipelago).
2. Copy `manual_linuxfromscratch_tofpfl/` into `worlds/`.
3. `python ModuleUpdate.py --yes` then `python Launcher.py "Build APWorlds"`.
4. The result is `build/apworlds/manual_linuxfromscratch_tofpfl.apworld` — drop it in
   Archipelago's `custom_worlds/` folder, generate a template YAML in the launcher, and host away.

Players connect with the **Manual Client** and check off book sections as they complete them.

## Editing

- All content lives in `build_data.py` — change a title, add a package, tweak `requires`, re-run.
- The script validates that every `place_item`/`requires` reference resolves and that every
  progression/useful item is placed exactly once.
- Section numbering follows LFS 12.0's TOC; ch 8 packages are numbered sequentially (8.3+).
