# Linux From Scratch Manual — Complete Player Setup Guide

This guide covers **both halves** of playing this world: installing the
Archipelago side, and preparing the machine you will actually build Linux
From Scratch on. Do both before your group generates a seed — the checklist
is useless if nobody has a build environment ready.

You need:

- **Archipelago** (launcher + server tools)
- **The Manual Client** (the checklist tracker for this world)
- **A Linux build environment** — a VM is strongly recommended
- **The LFS 12.0 book** (free at linuxfromscratch.org)
- Time. A full LFS build is most of a day of compiling. Bring coffee.

---

## Part 1 — Install Archipelago

1. Download Archipelago from <https://archipelago.gg> (follow the
   [official setup tutorial](https://archipelago.gg/tutorial/Archipelago/setup/en)
   if this is your first time) and install it.
2. Get `manual_linuxfromscratch_tofpfl.apworld` from whoever is hosting your
   seed (or the world's release page). Install it by double-clicking it, or
   drop it into `Archipelago/custom_worlds/` and restart the launcher.
3. Verify it appears: Archipelago Launcher → *Generate Template Options* →
   you should see **LinuxFromScratch** in the world list. Generate a player
   YAML and save it — you'll send it to the host.

### Get the Manual Client

The Manual Client is what you actually check boxes in. It is **not** part of
stock Archipelago — it comes from the Manual project's own `.apworld`:

1. Download the latest release `.apworld` from
   <https://github.com/ManualForArchipelago/Manual/releases/latest>
2. Drop it into the same `Archipelago/custom_worlds/` folder.
3. Restart the launcher — a **Manual Client** button now appears (scroll
   down in the launcher if you don't see it).

## Part 2 — Set up your LFS build environment

This is the half people forget. The randomizer does not build Linux for
you — you do, for real.

1. **Use a VM.** LFS involves partitioning disks and installing bootloaders.
   Do not do this on your daily machine.
   - VMware/VirtualBox/Hyper-V all work. Give it **2+ CPU cores, 4+ GB RAM,
     and 20+ GB of disk** — compiling GCC and glibc is not gentle.
2. **Take a snapshot before you start.** You *will* want to redo chapters.
   Snapshots are free; repartitioning by hand is not.
3. **Install a host distro inside the VM** — Debian, Ubuntu, Fedora, any
   modern one. The LFS book's partitioning chapter (ch 2) applies to the
   VM's *virtual* disk, which is exactly what you want: the host distro
   lives on one partition, LFS gets built on another (or a second virtual
   disk).
4. **Get the book.** Read <https://www.linuxfromscratch.org/lfs/view/12.0/>
   alongside the build. The checklist locations are named after book
   sections, so "8.35. Bash-5.2.15" means *that exact section*.
5. **Follow the honor system.** When the tracker gives you an item like
   `Glibc` or `Coreutils`, that means you are *allowed* to have built it —
   not that the game installed it. Build it in your VM, then check the box.

## Part 3 — Join the MultiWorld

**If you're the host:** collect everyone's YAML files into Archipelago's
`Players/` folder, run `ArchipelagoGenerate.exe`, then host the output —
upload it at <https://archipelago.gg/start-playing>, or run
`ArchipelagoServer.exe` and pick the file from `output/` to self-host.

**Everyone else:**

1. The host sends you the server address/port and the generated seed.
2. Open the **Manual Client** button in the Archipelago Launcher. Enter:
   - Server address and port
   - Your player slot name (the name on your YAML)
   - Manual Game ID: `Manual_LinuxFromScratch_tofpfl` — exactly, don't
     change it
3. Click **Connect**, then open the **Manual** tab — the randomized
   checklist of every LFS book section appears.
4. Work through the book. When you finish a section, **check it off**. The
   item it produced lands in your inventory.

### Reading the checklist

- **Greyed-out / unchecked sections** need their dependencies first.
  Chapter 8 packages carry real LFS dependency requirements — you cannot
  check `Coreutils` before the toolchain exists, just like you can't
  `./configure` it.
- **`Temporary System Complete`** (an automatic event) fires when all 17
  temporary-system milestones are checked. That unlocks chroot.
- **Victory is chosen by the `goal` option** in your YAML. The default is
  **Daily Driver (Extended Goal)** — you must finish the BLFS desktop
  (`Xorg Server` or `Wayland`, plus `Desktop Environment` and `Web Browser`).
  Pick **Base LFS (Fast Goal)** instead and victory is just
  `11.3. Rebooting the System` — a bootable LFS system. BLFS locations and
  items stay in the world either way; with Base LFS they are purely optional
  bonus checks and can never gate your win.

### Trading

Items you find can be sent to other players. Since "items" are build
artifacts, sending `GCC` to a friend means they're cleared to consider GCC
installed. Coordinate — a friend who already built Bash can save you hours.

## Part 4 — Actually build Linux

1. Follow LFS 12.0 chapter by chapter in your VM.
2. After each section: did it succeed? Then check the box.
3. If a build fails, **fix it before checking anything off** — the
   checklist cannot verify your compiler output, only you can.
4. Chapter 10 ends with a real reboot into your hand-built system. That is
   the point of the whole exercise. Enjoy it.

## Troubleshooting

- **A check won't let me check it / it's not in logic** — its dependencies
  aren't met. Check the book's dependency appendix; the world mirrors it.
- **Manual Client won't connect** — verify the game ID is exactly
  `Manual_LinuxFromScratch_tofpfl` and you're on the right port.
- **I bricked my VM** — this is why you took a snapshot. Restore it, fix
  the actual build, then update the checklist.
- **DeathLink** is intentionally disabled in this release. If a future
  version enables it, a deathlink means "your build suffered a failure"
  (kernel panic, OOM kill, power loss). The correct response is to re-run
  `make` — nothing already installed, checked off, or received is ever
  removed by the randomizer.
