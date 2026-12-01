# Linux From Scratch — Manual Randomizer Setup Guide

This Manual world turns the *Linux From Scratch 12.0* book into an
Archipelago randomizer. Every location is a section of the book; every item
is a package or milestone you actually build. There is no mod and no game
client — you play a real LFS build on a real machine (or VM) and check off
sections in the Manual client as you complete them.

## Required Software

- **Archipelago** (the multiworld server/launcher)
- **The Manual Client** (the checklist client for this world)
- **A host OS capable of building LFS** — any modern Linux distro works.
  Windows users should build inside a **VM** (not WSL2 — LFS installs a
  real kernel and bootloader, which WSL2 cannot boot)
- **The LFS 12.0 book** (or BLFS for the Beyond-LFS region)
- Patience, and roughly a day of compile time for a full run

## Installation Procedures

1. Install Archipelago on the host machine.
2. Install this world's `.apworld` into Archipelago's `custom_worlds/`
   folder (see "Building the .apworld" in the project README if you are the
   world author; players just drop the file in).
3. Install the Manual Client on every player machine: download the release
   `.apworld` from
   <https://github.com/ManualForArchipelago/Manual/releases/latest>, drop it
   in `custom_worlds/` next to this world, and restart the launcher — a
   "Manual Client" button appears.
4. The host collects everyone's YAMLs into `Players/`, runs
   `ArchipelagoGenerate.exe`, and hosts the output (upload at
   archipelago.gg/start-playing, or self-host with `ArchipelagoServer.exe`).
5. Each player generates their own YAML via the launcher's
   *Generate Template Options* and sends it to the host. No per-player game
   files are needed — the "game" is the book itself.

## Joining a MultiWorld Game

1. Receive the host's connection info (address/port) and the seed's YAML
   template.
2. Generate your player YAML in the Archipelago launcher and give it to the
   host.
3. Start the Manual Client, connect with the provided address/port and your
   player name.
4. The location list is the LFS table of contents. Work through the book;
   when you finish a section, check it off. The item it produced appears in
   your inventory — but you must *not use it in the real build* until the
   tracker says you actually have it (the honor system).
5. Progression items gate later sections automatically: you cannot check
   "Entering the Chroot Environment" until the temporary system is complete,
   and chapter 8 package checks carry their real LFS dependencies.
6. The `goal` option picks the victory condition. Default is
   **Daily Driver (Extended Goal)** — finish the BLFS desktop (Xorg or
   Wayland + desktop environment + web browser). Choose
   **Base LFS (Fast Goal)** for the shorter run: victory is just
   `11.3. Rebooting the System`, and all BLFS content becomes optional.

## Multiplayer Manual

- Every player builds their own LFS system (or works through the book
  together on shared machines — your choice; the randomizer doesn't care).
- Items found in one player's world can be sent to others. Since items are
  build artifacts, "sending" means the recipient is allowed to consider
  that package installed — e.g., a friend who already built `GCC` can send
  it to you so your `Coreutils` check becomes logical.
- There is no enforcement. If you use an item before receiving it, you are
  cheating yourself and anyone trading with you.

## Game Troubleshooting

- **A check is greyed out / not in logic** — its `requires` aren't met.
  Chapter 8 packages need their documented LFS dependencies first; the
  toolchain chain (ch 5→6→7) is strict by design.
- **"Temporary System Complete" won't trigger** — all 15 ch 6 temp tools
  plus Binutils/GCC Pass 2 must be checked. The ch 7 tools (Gettext, Bison,
  Perl, Python, Texinfo, Util-linux) are *not* part of it — they are built
  after entering chroot.
- **GRUB confusion** — `GRUB-2.06` is the compiled package (ch 8);
  `GRUB` is the configured bootloader (ch 10.4). You need both for victory.
- **Build actually failed** — fix the real build first, *then* check the
  section. The checklist never lies about what it can't verify.
- **DeathLink (currently disabled)** — if enabled in a future version, a
  deathlink means "your build environment suffered a failure" (power loss,
  kernel panic, OOM kill). The intended response is non-destructive: re-run
  `make`/`make install` for the package you were building. Nothing already
  installed, checked off, or received is ever lost — the Manual client
  cannot delete files. DeathLink stays off until this behavior is playtested.
