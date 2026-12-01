#!/usr/bin/env python3
"""Generates the Archipelago Manual world data files for 'Linux From Scratch'.

The "game" being randomized is the Linux From Scratch book (LFS 12.0).
Locations are book sections; items are the artifacts/packages you build.

Chapter 8 package prerequisites are derived from LFS 12.0 Appendix C
("Dependencies") -- only "Installation depends on" edges are used, filtered
to dependencies that appear *earlier* in the book's own build order. That
filter is what keeps the graph acyclic and correctly models the LFS
bootstrap: packages built before the final GCC/Binutils/Coreutils exist do
not require them (the temporary toolchain satisfies those deps), while
later packages do.

Run:  python build_data.py
Output: manual_linuxfromscratch_tofpfl/data/*.json
"""

import json
import os
import re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "manual_linuxfromscratch_tofpfl", "data")

SCHEMA = "https://github.com/ManualForArchipelago/Manual/raw/main/schemas/Manual.%s.schema.json"

# ------------------------------------------------------- version pins -----
# LFS book version this world models. Bump these when updating to a new
# LFS release; section titles embed them automatically.
LFS_VERSION = "12.0"
V = {
    "binutils": "2.41",
    "gcc": "13.2.0",
    "glibc": "2.38",
    "kernel": "6.4.12",
    "headers": "6.4.12",
    "bootscripts": "20230728",
    "udev": "254",          # systemd version udev is taken from
}

# ------------------------------------------------------------- items ----
# (name, kind, category)
# kind: "prog" = progression, "useful" = useful, "filler" = filler
# NOTE: any item referenced by a `requires` is forced to progression below.
ITEMS = [
    # --- Preparation (Part II) ---
    ("Partitioned LFS Filesystem", "prog", "Preparation"),
    ("Source Packages and Patches", "prog", "Preparation"),
    ("LFS Directory Layout", "prog", "Preparation"),
    ("Build Environment", "prog", "Preparation"),

    # --- Cross toolchain (Part III, ch 5-6) ---
    ("Cross Binutils", "prog", "Cross Toolchain"),
    ("Cross GCC Pass 1", "prog", "Cross Toolchain"),
    ("Linux API Headers", "prog", "Cross Toolchain"),
    ("Glibc (Temporary)", "prog", "Cross Toolchain"),
    ("Libstdc++", "prog", "Cross Toolchain"),
    ("Binutils Pass 2", "prog", "Cross Toolchain"),
    ("GCC Pass 2", "prog", "Cross Toolchain"),

    # --- Temporary system tools (ch 6-7) ---
    ("Temp M4", "prog", "Temporary System"),
    ("Temp Ncurses", "prog", "Temporary System"),
    ("Temp Bash", "prog", "Temporary System"),
    ("Temp Coreutils", "prog", "Temporary System"),
    ("Temp Diffutils", "prog", "Temporary System"),
    ("Temp File", "prog", "Temporary System"),
    ("Temp Findutils", "prog", "Temporary System"),
    ("Temp Gawk", "prog", "Temporary System"),
    ("Temp Grep", "prog", "Temporary System"),
    ("Temp Gzip", "prog", "Temporary System"),
    ("Temp Make", "prog", "Temporary System"),
    ("Temp Patch", "prog", "Temporary System"),
    ("Temp Sed", "prog", "Temporary System"),
    ("Temp Tar", "prog", "Temporary System"),
    ("Temp XZ Utils", "prog", "Temporary System"),
    ("Temp Gettext", "useful", "Temporary System"),
    ("Temp Bison", "useful", "Temporary System"),
    ("Temp Perl", "useful", "Temporary System"),
    ("Temp Python", "useful", "Temporary System"),
    ("Temp Texinfo", "useful", "Temporary System"),
    ("Temp Util-linux", "useful", "Temporary System"),
    ("Chroot Environment", "prog", "Temporary System"),

    # --- Basic system software (ch 8) ---
    ("Man-pages", "useful", "System Software"),
    ("Iana-Etc", "useful", "System Software"),
    ("Glibc", "useful", "System Software"),
    ("Zlib", "useful", "System Software"),
    ("Bzip2", "useful", "System Software"),
    ("XZ Utils", "useful", "System Software"),
    ("Zstd", "useful", "System Software"),
    ("File", "useful", "System Software"),
    ("Readline", "useful", "System Software"),
    ("M4", "useful", "System Software"),
    ("Bc", "useful", "System Software"),
    ("Flex", "useful", "System Software"),
    ("Tcl", "useful", "System Software"),
    ("Expect", "useful", "System Software"),
    ("DejaGNU", "useful", "System Software"),
    ("Binutils", "useful", "System Software"),
    ("GMP", "useful", "System Software"),
    ("MPFR", "useful", "System Software"),
    ("MPC", "useful", "System Software"),
    ("Attr", "useful", "System Software"),
    ("ACL", "useful", "System Software"),
    ("Libcap", "useful", "System Software"),
    ("Libxcrypt", "useful", "System Software"),
    ("Shadow", "useful", "System Software"),
    ("GCC", "useful", "System Software"),
    ("Pkgconf", "useful", "System Software"),
    ("Ncurses", "useful", "System Software"),
    ("Sed", "useful", "System Software"),
    ("Psmisc", "useful", "System Software"),
    ("Gettext", "useful", "System Software"),
    ("Bison", "useful", "System Software"),
    ("Grep", "useful", "System Software"),
    ("Bash", "useful", "System Software"),
    ("Libtool", "useful", "System Software"),
    ("GDBM", "useful", "System Software"),
    ("Gperf", "useful", "System Software"),
    ("Expat", "useful", "System Software"),
    ("Inetutils", "useful", "System Software"),
    ("Less", "useful", "System Software"),
    ("Perl", "useful", "System Software"),
    ("XML Parser", "useful", "System Software"),
    ("Intltool", "useful", "System Software"),
    ("Autoconf", "useful", "System Software"),
    ("Automake", "useful", "System Software"),
    ("OpenSSL", "useful", "System Software"),
    ("Kmod", "useful", "System Software"),
    ("Libelf", "useful", "System Software"),
    ("Libffi", "useful", "System Software"),
    ("Python", "useful", "System Software"),
    ("Flit-Core", "useful", "System Software"),
    ("Wheel", "useful", "System Software"),
    ("Ninja", "useful", "System Software"),
    ("Meson", "useful", "System Software"),
    ("Coreutils", "useful", "System Software"),
    ("Check", "useful", "System Software"),
    ("Diffutils", "useful", "System Software"),
    ("Gawk", "useful", "System Software"),
    ("Findutils", "useful", "System Software"),
    ("Groff", "useful", "System Software"),
    ("GRUB-2.06", "useful", "System Software"),
    ("Gzip", "useful", "System Software"),
    ("IPRoute2", "useful", "System Software"),
    ("Kbd", "useful", "System Software"),
    ("Libpipeline", "useful", "System Software"),
    ("Make", "useful", "System Software"),
    ("Patch", "useful", "System Software"),
    ("Tar", "useful", "System Software"),
    ("Texinfo", "useful", "System Software"),
    ("Vim", "useful", "System Software"),
    ("MarkupSafe", "useful", "System Software"),
    ("Jinja2", "useful", "System Software"),
    ("Udev", "useful", "System Software"),
    ("Man-DB", "useful", "System Software"),
    ("Procps", "useful", "System Software"),
    ("Util-linux", "useful", "System Software"),
    ("E2fsprogs", "useful", "System Software"),
    ("Sysklogd", "useful", "System Software"),
    ("Sysvinit", "useful", "System Software"),

    # --- System configuration (ch 9) ---
    ("LFS-Bootscript", "useful", "System Configuration"),
    ("Network Configuration", "useful", "System Configuration"),
    ("Bash Startup Files", "useful", "System Configuration"),

    # --- Boot (ch 10-11) ---
    ("fstab", "prog", "Boot"),
    ("Linux Kernel", "prog", "Boot"),
    ("GRUB", "prog", "Boot"),
    ("Get Counted Certificate", "useful", "Boot"),

    # --- Beyond LFS (BLFS) ---
    ("Xorg Server", "prog", "Beyond LFS"),
    ("Wayland", "prog", "Beyond LFS"),
    ("GTK 3", "useful", "Beyond LFS"),
    ("Desktop Environment", "prog", "Beyond LFS"),
    ("Web Browser", "prog", "Beyond LFS"),

    # --- Friction (filler) ---
    ("Coffee", "filler", "Friction"),
    ("Kernel Panics", "filler", "Friction"),
    ("Sudo Slip-ups", "filler", "Friction"),
    ("Segmentation Faults", "filler", "Friction"),
    ("Missing Dependencies", "filler", "Friction"),
    ("Page Faults During Compile", "filler", "Friction"),
]

FILLER_COUNTS = {
    "Coffee": 12,
    "Kernel Panics": 6,
    "Sudo Slip-ups": 8,
    "Segmentation Faults": 10,
    "Missing Dependencies": 15,
    "Page Faults During Compile": 5,
}

KIND_FLAG = {"prog": "progression", "useful": "useful", "filler": "filler"}

# ------------------------------------------- Appendix C dependency data ----
# "Installation depends on" lists transcribed from LFS 12.0 Appendix C
# (appendices/dependencies.html). Names are normalized and mapped onto our
# item names below; edges pointing at items that appear LATER in the book
# are dropped (those deps are satisfied by the temporary toolchain).
APPENDIX_DEPS = {
    "Acl": "Attr, Bash, Binutils, Coreutils, GCC, Gettext, Grep, M4, Make, Perl, Sed, Texinfo",
    "Attr": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, M4, Make, Perl, Sed, Texinfo",
    "Autoconf": "Bash, Coreutils, Grep, M4, Make, Perl, Sed, Texinfo",
    "Automake": "Autoconf, Bash, Coreutils, Gettext, Grep, M4, Make, Perl, Sed, Texinfo",
    "Bash": "Bash, Binutils, Bison, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, Make, Ncurses, Patch, Readline, Sed, Texinfo",
    "Bc": "Bash, Binutils, Coreutils, GCC, Glibc, Grep, Make, Readline",
    "Binutils": "Bash, Binutils, Coreutils, Diffutils, File, Flex, Gawk, GCC, Glibc, Grep, Make, Perl, Sed, Texinfo, Zlib",
    "Bison": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, M4, Make, Perl, Sed",
    "Bzip2": "Bash, Binutils, Coreutils, Diffutils, GCC, Glibc, Make, Patch",
    "Check": "Gawk, GCC, Grep, Make, Sed, Texinfo",
    "Coreutils": "Autoconf, Automake, Bash, Binutils, Coreutils, GCC, Gettext, Glibc, GMP, Grep, Libcap, Make, OpenSSL, Patch, Perl, Sed, Texinfo",
    "DejaGNU": "Bash, Coreutils, Diffutils, Expect, GCC, Grep, Make, Sed, Texinfo",
    "Diffutils": "Bash, Binutils, Coreutils, Gawk, GCC, Gettext, Glibc, Grep, Make, Sed, Texinfo",
    "E2fsprogs": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, Gzip, Make, Pkgconf, Sed, Texinfo, Util-linux",
    "Expat": "Bash, Binutils, Coreutils, Gawk, GCC, Glibc, Grep, Make, Sed",
    "Expect": "Bash, Binutils, Coreutils, Diffutils, GCC, Glibc, Grep, Make, Patch, Sed, Tcl",
    "File": "Bash, Binutils, Bzip2, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, Make, Sed, Xz, Zlib",
    "Findutils": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, Make, Sed, Texinfo",
    "Flex": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, M4, Make, Patch, Sed, Texinfo",
    "Flit-Core": "Python",
    "Gawk": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, GMP, Grep, Make, MPFR, Patch, Readline, Sed, Texinfo",
    "GCC": "Bash, Binutils, Coreutils, Diffutils, Findutils, Gawk, GCC, Gettext, Glibc, GMP, Grep, Libxcrypt, M4, Make, MPC, MPFR, Patch, Perl, Sed, Tar, Texinfo, Zstd",
    "GDBM": "Bash, Binutils, Coreutils, Diffutils, GCC, Grep, Make, Sed",
    "Gettext": "Bash, Binutils, Coreutils, Gawk, GCC, Glibc, Grep, Make, Ncurses, Sed, Texinfo",
    "Glibc": "Bash, Binutils, Bison, Coreutils, Diffutils, Gawk, GCC, Gettext, Grep, Gzip, Linux API Headers, Make, Perl, Python, Sed, Texinfo",
    "GMP": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, M4, Make, Sed, Texinfo",
    "Gperf": "Bash, Binutils, Coreutils, GCC, Glibc, Make",
    "Grep": "Bash, Binutils, Coreutils, Diffutils, GCC, Gettext, Glibc, Grep, Make, Patch, Sed, Texinfo",
    "Groff": "Bash, Binutils, Bison, Coreutils, Gawk, GCC, Glibc, Grep, Make, Patch, Sed, Texinfo",
    "GRUB": "Bash, Binutils, Bison, Coreutils, Diffutils, GCC, Gettext, Glibc, Grep, Make, Ncurses, Sed, Texinfo, Xz",
    "Gzip": "Bash, Binutils, Coreutils, GCC, Glibc, Grep, Make, Sed, Texinfo",
    "Iana-Etc": "Coreutils",
    "Inetutils": "Bash, Binutils, Coreutils, GCC, Glibc, Grep, Make, Ncurses, Patch, Sed, Texinfo, Zlib",
    "Intltool": "Bash, Gawk, Glibc, Make, Perl, Sed, XML::Parser",
    "IPRoute2": "Bash, Bison, Coreutils, Flex, GCC, Glibc, Make, Libcap, Libelf, Linux API Headers, Pkgconf, Zlib",
    "Kbd": "Bash, Binutils, Bison, Check, Coreutils, Flex, GCC, Gettext, Glibc, Gzip, Make, Patch, Sed",
    "Kmod": "Bash, Binutils, Bison, Coreutils, Flex, GCC, Gettext, Glibc, Gzip, Make, OpenSSL, Pkgconf, Sed, Xz, Zlib",
    "Less": "Bash, Binutils, Coreutils, Diffutils, GCC, Glibc, Grep, Make, Ncurses, Sed",
    "Libcap": "Attr, Bash, Binutils, Coreutils, GCC, Glibc, Perl, Make, Sed",
    "Libelf": "Bash, Binutils, Bzip2, Coreutils, GCC, Glibc, Make, Xz, Zlib, Zstd",
    "Libffi": "Bash, Binutils, Coreutils, GCC, Glibc, Make, Sed",
    "Libpipeline": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, Make, Sed, Texinfo",
    "Libtool": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, Make, Sed, Texinfo",
    "Libxcrypt": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, Make, Perl, Sed",
    "Linux": "Bash, Bc, Binutils, Coreutils, Diffutils, Findutils, GCC, Glibc, Grep, Gzip, Kmod, Libelf, Make, Ncurses, OpenSSL, Perl, Sed",
    "M4": "Bash, Binutils, Coreutils, GCC, Glibc, Grep, Make, Sed, Texinfo",
    "Make": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, Make, Sed, Texinfo",
    "Man-DB": "Bash, Binutils, Bzip2, Coreutils, Flex, GCC, GDBM, Gettext, Glibc, Grep, Groff, Gzip, Less, Libpipeline, Make, Pkgconf, Sed, Xz",
    "Man-Pages": "Bash, Coreutils, Make",
    "Meson": "Ninja, Python",
    "MPC": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, GMP, Make, MPFR, Sed, Texinfo",
    "MPFR": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, GMP, Make, Sed, Texinfo",
    "Ncurses": "Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Grep, Make, Patch, Sed",
    "Ninja": "Binutils, Coreutils, GCC, Python",
    "OpenSSL": "Binutils, Coreutils, GCC, Make, Perl",
    "Patch": "Bash, Binutils, Coreutils, GCC, Glibc, Grep, Make, Sed",
    "Perl": "Bash, Binutils, Coreutils, Gawk, GCC, GDBM, Glibc, Grep, Groff, Libxcrypt, Make, Sed, Zlib",
    "Pkgconf": "Bash, Binutils, Coreutils, Gawk, GCC, Glibc, Grep, Make, Sed",
    "Procps-ng": "Bash, Binutils, Coreutils, GCC, Glibc, Make, Ncurses, Pkgconf",
    "Psmisc": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, Make, Ncurses, Sed",
    "Python": "Bash, Binutils, Coreutils, Expat, GCC, Gdbm, Gettext, Glibc, Grep, Libffi, Libxcrypt, Make, Ncurses, OpenSSL, Pkgconf, Sed, Util-linux",
    "Readline": "Bash, Binutils, Coreutils, Gawk, GCC, Glibc, Grep, Make, Ncurses, Patch, Sed, Texinfo",
    "Sed": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, Make, Sed, Texinfo",
    "Shadow": "Acl, Attr, Bash, Binutils, Coreutils, Diffutils, Findutils, Gawk, GCC, Gettext, Glibc, Grep, Libcap, Libxcrypt, Make, Sed",
    "Sysklogd": "Binutils, Coreutils, GCC, Glibc, Make, Patch",
    "Sysvinit": "Binutils, Coreutils, GCC, Glibc, Make, Sed",
    "Tar": "Acl, Attr, Bash, Binutils, Bison, Coreutils, GCC, Gettext, Glibc, Grep, Inetutils, Make, Sed, Texinfo",
    "Tcl": "Bash, Binutils, Coreutils, Diffutils, GCC, Glibc, Grep, Make, Sed",
    "Texinfo": "Bash, Binutils, Coreutils, GCC, Gettext, Glibc, Grep, Make, Ncurses, Patch, Sed",
    "Udev": "Acl, Bash, Binutils, Coreutils, Diffutils, Gawk, GCC, Glibc, Gperf, Grep, Jinja2, Libcap, Libxcrypt, Meson, OpenSSL, Pkgconf, Sed, Util-linux, Zstd",
    "Util-linux": "Bash, Binutils, Coreutils, Diffutils, File, Findutils, Gawk, GCC, Gettext, Glibc, Grep, Make, Ncurses, Pkgconf, Sed, Udev, Zlib",
    "Vim": "Acl, Attr, Bash, Binutils, Coreutils, Diffutils, GCC, Glibc, Grep, Make, Ncurses, Sed",
    "Wheel": "Python, Flit-core",
    "XML::Parser": "Bash, Binutils, Coreutils, Expat, GCC, Glibc, Make, Perl",
    "Xz": "Bash, Binutils, Coreutils, Diffutils, GCC, Glibc, Make",
    "Zlib": "Bash, Binutils, Coreutils, GCC, Glibc, Make, Sed",
    "Zstd": "Binutils, Coreutils, GCC, Glibc, Gzip, Make, Xz, Zlib",
}

# Appendix-C names that don't normalize onto our item names.
NAME_ALIASES = {
    "xz": "XZ Utils",
    "procps-ng": "Procps",
    "linux": "Linux Kernel",
}


def norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


# Build normalized-name -> item-name lookup.
ITEM_NORM = {norm(n): n for n, _, _ in ITEMS}
for alias, target in NAME_ALIASES.items():
    ITEM_NORM[norm(alias)] = target

# ------------------------------------------------------------- locations ---
REGION_INTRO = "I. Introduction"
REGION_PREP = "II. Preparing for the Build"
REGION_TEMP = "III. Cross Toolchain and Temporary Tools"
REGION_SYSTEM = "IV. Building the LFS System"
REGION_BOOT = "V. Making the LFS System Bootable"
REGION_BLFS = "VI. Beyond LFS"

CH1 = [
    ("1.1. How to Build an LFS System", None, None),
    ("1.2. What's new since the last release", None, None),
    ("1.3. Changelog", None, None),
    ("1.4. Resources", None, None),
    ("1.5. Help", None, None),
]

CH2_4 = [
    ("2.1. Introduction", None, None),
    ("2.2. Host System Requirements", None, None),
    ("2.3. Building LFS in Stages", None, None),
    ("2.4. Creating a New Partition", "Partitioned LFS Filesystem", None),
    ("2.5. Creating a File System on the Partition", None, "|Partitioned LFS Filesystem|"),
    ("2.6. Setting The $LFS Variable", None, "|Partitioned LFS Filesystem|"),
    ("2.7. Mounting the New Partition", None, "|Partitioned LFS Filesystem|"),
    ("3.1. Introduction", None, None),
    ("3.2. All Packages", "Source Packages and Patches", "|Partitioned LFS Filesystem|"),
    ("3.3. Needed Patches", None, "|Source Packages and Patches|"),
    ("4.1. Introduction", None, "|Source Packages and Patches|"),
    ("4.2. Creating a Limited Directory Layout in the LFS Filesystem",
     "LFS Directory Layout", "|Partitioned LFS Filesystem|"),
    ("4.3. Adding the LFS User", None, "|LFS Directory Layout|"),
    ("4.4. Setting Up the Environment", "Build Environment", "|LFS Directory Layout|"),
    ("4.5. About SBUs", None, "|Build Environment|"),
    ("4.6. About the Test Suites", None, "|Build Environment|"),
]

PARTINTRO = [
    ("0.1. Introduction", None, "|Build Environment|"),
    ("0.2. Toolchain Technical Notes", None, "|Build Environment|"),
    ("0.3. General Compilation Instructions", None, "|Build Environment|"),
]

CH5 = [
    ("5.1. Introduction", None, "|Build Environment|"),
    ("5.2. Binutils-%s - Pass 1" % V["binutils"], "Cross Binutils", "|Build Environment|"),
    ("5.3. GCC-%s - Pass 1" % V["gcc"], "Cross GCC Pass 1", "|Cross Binutils|"),
    ("5.4. Linux-%s API Headers" % V["headers"], "Linux API Headers", "|Cross GCC Pass 1|"),
    ("5.5. Glibc-%s" % V["glibc"], "Glibc (Temporary)", "|Linux API Headers|"),
    ("5.6. Libstdc++ from GCC-%s" % V["gcc"], "Libstdc++", "|Glibc (Temporary)|"),
]

# ch 6: temporary tools, then binutils/gcc pass 2
CH6_PKG = [
    ("M4-1.4.19", "Temp M4"),
    ("Ncurses-6.4", "Temp Ncurses"),
    ("Bash-5.2.15", "Temp Bash"),
    ("Coreutils-9.3", "Temp Coreutils"),
    ("Diffutils-3.10", "Temp Diffutils"),
    ("File-5.45", "Temp File"),
    ("Findutils-4.9.0", "Temp Findutils"),
    ("Gawk-5.2.2", "Temp Gawk"),
    ("Grep-3.11", "Temp Grep"),
    ("Gzip-1.12", "Temp Gzip"),
    ("Make-4.4.1", "Temp Make"),
    ("Patch-2.7.6", "Temp Patch"),
    ("Sed-4.9", "Temp Sed"),
    ("Tar-1.35", "Temp Tar"),
    ("Xz-5.4.4", "Temp XZ Utils"),
    ("Binutils-%s - Pass 2" % V["binutils"], "Binutils Pass 2"),
    ("GCC-%s - Pass 2" % V["gcc"], "GCC Pass 2"),
]

CH6 = [("6.1. Introduction", None, "|Libstdc++|")]
for i, (title, item) in enumerate(CH6_PKG):
    num = i + 2
    if item == "GCC Pass 2":
        req = "|Binutils Pass 2|"
    else:
        req = "|Libstdc++|"
    CH6.append((f"6.{num}. {title}", item, req))

CH7 = [
    ("7.1. Introduction", None, "|GCC Pass 2|"),
    ("7.2. Changing Ownership", None, "|GCC Pass 2|"),
    ("7.3. Preparing Virtual Kernel File Systems", None, "|GCC Pass 2|"),
    ("7.4. Entering the Chroot Environment", "Chroot Environment",
     "|Temporary System Complete|"),
    ("7.5. Creating Directories", None, "|Chroot Environment|"),
    ("7.6. Creating Essential Files and Symlinks", None, "|Chroot Environment|"),
    ("7.7. Gettext-0.22", "Temp Gettext", "|Chroot Environment|"),
    ("7.8. Bison-3.8.2", "Temp Bison", "|Chroot Environment|"),
    ("7.9. Perl-5.38.0", "Temp Perl", "|Chroot Environment|"),
    ("7.10. Python-3.11.4", "Temp Python", "|Chroot Environment|"),
    ("7.11. Texinfo-7.0.3", "Temp Texinfo", "|Chroot Environment|"),
    ("7.12. Util-linux-2.39.1", "Temp Util-linux", "|Chroot Environment|"),
    ("7.13. Cleaning up and Saving the Temporary System", None, "|Chroot Environment|"),
]

# ch 8 packages: (book title, item name)
CH8_PKG = [
    ("Man-pages-6.05.01", "Man-pages"),
    ("Iana-Etc-20230810", "Iana-Etc"),
    ("Glibc-%s" % V["glibc"], "Glibc"),
    ("Zlib-1.2.13", "Zlib"),
    ("Bzip2-1.0.8", "Bzip2"),
    ("Xz-5.4.4", "XZ Utils"),
    ("Zstd-1.5.5", "Zstd"),
    ("File-5.45", "File"),
    ("Readline-8.2", "Readline"),
    ("M4-1.4.19", "M4"),
    ("Bc-6.6.0", "Bc"),
    ("Flex-2.6.4", "Flex"),
    ("Tcl-8.6.13", "Tcl"),
    ("Expect-5.45.4", "Expect"),
    ("DejaGNU-1.6.3", "DejaGNU"),
    ("Binutils-%s" % V["binutils"], "Binutils"),
    ("GMP-6.3.0", "GMP"),
    ("MPFR-4.2.0", "MPFR"),
    ("MPC-1.3.1", "MPC"),
    ("Attr-2.5.1", "Attr"),
    ("Acl-2.3.1", "ACL"),
    ("Libcap-2.69", "Libcap"),
    ("Libxcrypt-4.4.36", "Libxcrypt"),
    ("Shadow-4.13", "Shadow"),
    ("GCC-%s" % V["gcc"], "GCC"),
    ("Pkgconf-2.0.1", "Pkgconf"),
    ("Ncurses-6.4", "Ncurses"),
    ("Sed-4.9", "Sed"),
    ("Psmisc-23.6", "Psmisc"),
    ("Gettext-0.22", "Gettext"),
    ("Bison-3.8.2", "Bison"),
    ("Grep-3.11", "Grep"),
    ("Bash-5.2.15", "Bash"),
    ("Libtool-2.4.7", "Libtool"),
    ("GDBM-1.23", "GDBM"),
    ("Gperf-3.1", "Gperf"),
    ("Expat-2.5.0", "Expat"),
    ("Inetutils-2.4", "Inetutils"),
    ("Less-643", "Less"),
    ("Perl-5.38.0", "Perl"),
    ("XML::Parser-2.46", "XML Parser"),
    ("Intltool-0.51.0", "Intltool"),
    ("Autoconf-2.71", "Autoconf"),
    ("Automake-1.16.5", "Automake"),
    ("OpenSSL-3.1.2", "OpenSSL"),
    ("Kmod-30", "Kmod"),
    ("Libelf from Elfutils-0.189", "Libelf"),
    ("Libffi-3.4.4", "Libffi"),
    ("Python-3.11.4", "Python"),
    ("Flit-Core-3.9.0", "Flit-Core"),
    ("Wheel-0.41.1", "Wheel"),
    ("Ninja-1.11.1", "Ninja"),
    ("Meson-1.2.1", "Meson"),
    ("Coreutils-9.3", "Coreutils"),
    ("Check-0.15.2", "Check"),
    ("Diffutils-3.10", "Diffutils"),
    ("Gawk-5.2.2", "Gawk"),
    ("Findutils-4.9.0", "Findutils"),
    ("Groff-1.23.0", "Groff"),
    ("GRUB-2.06", "GRUB-2.06"),
    ("Gzip-1.12", "Gzip"),
    ("IPRoute2-6.4.0", "IPRoute2"),
    ("Kbd-2.6.1", "Kbd"),
    ("Libpipeline-1.5.7", "Libpipeline"),
    ("Make-4.4.1", "Make"),
    ("Patch-2.7.6", "Patch"),
    ("Tar-1.35", "Tar"),
    ("Texinfo-7.0.3", "Texinfo"),
    ("Vim-9.0.1677", "Vim"),
    ("MarkupSafe-2.1.3", "MarkupSafe"),
    ("Jinja2-3.1.2", "Jinja2"),
    ("Udev from Systemd-%s" % V["udev"], "Udev"),
    ("Man-DB-2.11.2", "Man-DB"),
    ("Procps-ng-4.0.3", "Procps"),
    ("Util-linux-2.39.1", "Util-linux"),
    ("E2fsprogs-1.47.0", "E2fsprogs"),
    ("Sysklogd-1.5.1", "Sysklogd"),
    ("Sysvinit-3.07", "Sysvinit"),
]

# Appendix-C package name -> CH8 item name (for dep lookup).
# "Linux" (kernel) and "GRUB" get their deps applied at their real sections.
APPENDIX_TO_ITEM = {
    "Acl": "ACL", "Attr": "Attr", "Autoconf": "Autoconf", "Automake": "Automake",
    "Bash": "Bash", "Bc": "Bc", "Binutils": "Binutils", "Bison": "Bison",
    "Bzip2": "Bzip2", "Check": "Check", "Coreutils": "Coreutils",
    "DejaGNU": "DejaGNU", "Diffutils": "Diffutils", "E2fsprogs": "E2fsprogs",
    "Expat": "Expat", "Expect": "Expect", "File": "File", "Findutils": "Findutils",
    "Flex": "Flex", "Flit-Core": "Flit-Core", "Gawk": "Gawk", "GCC": "GCC",
    "GDBM": "GDBM", "Gettext": "Gettext", "Glibc": "Glibc", "GMP": "GMP",
    "Gperf": "Gperf", "Grep": "Grep", "Groff": "Groff", "GRUB": "GRUB-2.06",
    "Gzip": "Gzip", "Iana-Etc": "Iana-Etc", "Inetutils": "Inetutils",
    "Intltool": "Intltool", "IPRoute2": "IPRoute2", "Kbd": "Kbd", "Kmod": "Kmod",
    "Less": "Less", "Libcap": "Libcap", "Libelf": "Libelf", "Libffi": "Libffi",
    "Libpipeline": "Libpipeline", "Libtool": "Libtool", "Libxcrypt": "Libxcrypt",
    "Linux": "Linux Kernel", "M4": "M4", "Make": "Make", "Man-DB": "Man-DB",
    "Man-Pages": "Man-pages", "Meson": "Meson", "MPC": "MPC", "MPFR": "MPFR",
    "Ncurses": "Ncurses", "Ninja": "Ninja", "OpenSSL": "OpenSSL", "Patch": "Patch",
    "Perl": "Perl", "Pkgconf": "Pkgconf", "Procps-ng": "Procps", "Psmisc": "Psmisc",
    "Python": "Python", "Readline": "Readline", "Sed": "Sed", "Shadow": "Shadow",
    "Sysklogd": "Sysklogd", "Sysvinit": "Sysvinit", "Tar": "Tar", "Tcl": "Tcl",
    "Texinfo": "Texinfo", "Udev": "Udev", "Util-linux": "Util-linux", "Vim": "Vim",
    "Wheel": "Wheel", "XML::Parser": "XML Parser", "Xz": "XZ Utils",
    "Zlib": "Zlib", "Zstd": "Zstd",
}


def appendix_requires(item_name: str, ch8_pos: dict) -> list[str]:
    """Real Appendix-C install deps for item_name, filtered to items that
    appear earlier in the book's build order. Returns item names."""
    pkg = next((k for k, v in APPENDIX_TO_ITEM.items() if v == item_name), None)
    if pkg is None or pkg not in APPENDIX_DEPS:
        return []
    deps = []
    for raw in APPENDIX_DEPS[pkg].split(","):
        raw = raw.strip()
        item = ITEM_NORM.get(norm(raw))
        if item is None or item == item_name:
            continue  # unknown name or self-dependency (bootstrap)
        # dep must appear earlier: ch8 items compare by book position;
        # anything outside ch8 (ch5 toolchain items) is always earlier.
        dep_pos = ch8_pos.get(item, -1)
        my_pos = ch8_pos.get(item_name, 10**9)
        if dep_pos >= 0 and dep_pos >= my_pos:
            continue  # dep is built later -> satisfied by temp system
        deps.append(item)
    # stable order, dedup
    seen, out = set(), []
    for d in deps:
        if d not in seen:
            seen.add(d)
            out.append(d)
    return out


# ch 8: numbered sections; deps computed after CH8_PKG exists
CH8 = [
    ("8.1. Introduction", None, "|Chroot Environment|"),
    ("8.2. Package Management", None, "|Chroot Environment|"),
]
_ch8_pos = {item: i for i, (_, item) in enumerate(CH8_PKG)}
for i, (title, item) in enumerate(CH8_PKG):
    deps = appendix_requires(item, _ch8_pos)
    req = "|Chroot Environment|"
    if deps:
        req += " and " + " and ".join(f"|{d}|" for d in deps)
    CH8.append((f"8.{i+3}. {title}", item, req))
CH8 += [
    (f"8.{len(CH8_PKG)+3}. About Debugging Symbols", None, "|Chroot Environment|"),
    (f"8.{len(CH8_PKG)+4}. Stripping", None, "|Chroot Environment|"),
    (f"8.{len(CH8_PKG)+5}. Cleaning Up", None, "|Chroot Environment|"),
]

CH9 = [
    ("9.1. Introduction", None, None),
    ("9.2. LFS-Bootscript-%s" % V["bootscripts"], "LFS-Bootscript", None),
    ("9.3. Overview of Device and Module Handling", None, None),
    ("9.4. Managing Devices", None, None),
    ("9.5. General Network Configuration", "Network Configuration", None),
    ("9.6. System V Bootscript Usage and Configuration", None, None),
    ("9.7. The Bash Shell Startup Files", "Bash Startup Files", None),
    ("9.8. Creating the /etc/inputrc File", None, None),
    ("9.9. Creating the /etc/shells File", None, None),
]

CH10_11 = [
    ("10.1. Introduction", None, None),
    ("10.2. Creating the /etc/fstab File", "fstab", None),
    ("10.3. Linux-%s" % V["kernel"], "Linux Kernel",
     " and ".join(f"|{d}|" for d in appendix_requires("Linux Kernel", _ch8_pos))),
    ("10.4. Using GRUB to Set Up the Boot Process", "GRUB",
     "|Linux Kernel| and |GRUB-2.06|"),
    ("11.1. The End", None, None),
    ("11.2. Get Counted", "Get Counted Certificate", None),
    ("11.3. Rebooting the System", None, "|Linux Kernel| and |GRUB| and |fstab| and |Sysvinit|"),
    ("11.4. Additional Resources", None, None),
    ("11.5. Getting Started After LFS", None, None),
]
VICTORY_LOC = "11.3. Rebooting the System"

BLFS = [
    ("BLFS.1. Introduction to Beyond LFS", None, "|Linux Kernel|"),
    ("BLFS.2. Xorg Server", "Xorg Server", "|Linux Kernel|"),
    ("BLFS.3. Wayland", "Wayland", "|Linux Kernel|"),
    ("BLFS.4. GTK 3", "GTK 3", "(|Xorg Server| or |Wayland|)"),
    ("BLFS.5. Desktop Environment", "Desktop Environment", "(|Xorg Server| or |Wayland|)"),
    ("BLFS.6. Web Browser", "Web Browser", "|Desktop Environment|"),
    ("BLFS.7. A Daily Driver", None,
     "(|Xorg Server| or |Wayland|) and |Desktop Environment| and |Web Browser|"),
]
BLFS_VICTORY = "BLFS.7. A Daily Driver"

# ------------------------------------------------------------ emit json ----

# Items referenced by requires must be progression. Collect dep targets
# first, then upgrade their classification.
ALL_LOCS = (CH1 + CH2_4 + PARTINTRO + CH5 + CH6 + CH7 + CH8 + CH9
            + CH10_11 + BLFS)
REQUIRED_ITEMS = set()
for _, _, req in ALL_LOCS:
    if req:
        for m in re.findall(r"\|([^|]+)\|", req):
            name = m.split(":")[0].strip()
            if name not in ("Temporary System Complete", "Bootable System"):
                REQUIRED_ITEMS.add(name)

ITEMS_FINAL = []
for name, kind, cat in ITEMS:
    if name in REQUIRED_ITEMS and kind != "prog":
        kind = "prog"
    ITEMS_FINAL.append((name, kind, cat))


def item_entry(name, kind, category):
    e = {"name": name, "category": [category]}
    flag = KIND_FLAG[kind]
    if flag == "filler":
        e["filler"] = True
        e["count"] = FILLER_COUNTS.get(name, 1)
    else:
        e[flag] = True
    return e


items_json = {
    "$schema": SCHEMA % "items",
    "data": [item_entry(*it) for it in ITEMS_FINAL],
}

LOC_SECTIONS = [
    (REGION_INTRO, CH1),
    (REGION_PREP, CH2_4),
    (REGION_TEMP, PARTINTRO + CH5 + CH6 + CH7),
    (REGION_SYSTEM, CH8 + CH9),
    (REGION_BOOT, CH10_11),
    (REGION_BLFS, BLFS),
]

locations = []
for region, sections in LOC_SECTIONS:
    for title, place_item, requires in sections:
        e = {"name": title, "region": region}
        if place_item:
            e["place_item"] = [place_item]
        if requires:
            e["requires"] = requires
        if title in (VICTORY_LOC, BLFS_VICTORY):
            e["victory"] = True
        locations.append(e)

locations_json = {"$schema": SCHEMA % "locations", "data": locations}

# Ch6 temporary tools that must ALL be complete before chroot entry:
# the 15 cross-compiled temp tools plus the pass-2 toolchain.
CH6_TEMP_ITEMS = [item for _, item in CH6_PKG[:15]]
TEMP_SYSTEM_REQ = ("|Binutils Pass 2| and |GCC Pass 2| and "
                   + " and ".join(f"|{i}|" for i in CH6_TEMP_ITEMS))

regions_json = {
    "$schema": SCHEMA % "regions",
    REGION_INTRO: {"starting": True, "connects_to": [REGION_PREP]},
    REGION_PREP: {"connects_to": [REGION_TEMP]},
    REGION_TEMP: {"connects_to": [REGION_SYSTEM], "requires": "|Build Environment|"},
    REGION_SYSTEM: {"connects_to": [REGION_BOOT], "requires": "|Chroot Environment|"},
    REGION_BOOT: {"connects_to": [REGION_BLFS],
                  "requires": "|Udev| and |Sysvinit|"},
    REGION_BLFS: {"requires": "|Bootable System|"},
}

events_json = {
    "$schema": SCHEMA % "events",
    "data": [
        {
            "name": "Temporary System Complete",
            "region": REGION_TEMP,
            "requires": TEMP_SYSTEM_REQ,
        },
        {
            "name": "Bootable System",
            "region": REGION_BOOT,
            "requires": "|Linux Kernel| and |GRUB| and |fstab| and |Sysvinit|",
        },
    ],
}

categories_json = {
    "$schema": SCHEMA % "categories",
    "Preparation": {"sort-key": "00"},
    "Cross Toolchain": {"sort-key": "10"},
    "Temporary System": {"sort-key": "20"},
    "System Software": {"sort-key": "30"},
    "System Configuration": {"sort-key": "40"},
    "Boot": {"sort-key": "50"},
    "Beyond LFS": {"sort-key": "60"},
    "Friction": {"sort-key": "99"},
}

game_json = {
    "$schema": SCHEMA % "game",
    "game": "LinuxFromScratch",
    "creator": "tofpfl",
    "filler_item_name": "Configure Errors and Compiler Warnings",
    "death_link": False,
}

meta_json = {
    "$schema": SCHEMA % "meta",
    "docs": {
        "apworld_description": [
            "Linux From Scratch: the book is the game.",
            "Every location is a section of the LFS %s book. Check off a section" % LFS_VERSION,
            "in the Manual client when you have actually done it, and receive the",
            "artifact you just built -- the cross toolchain, glibc, bash, the",
            "kernel, the bootloader. Chapter 8 package checks carry real LFS",
            "dependency requirements, so you cannot sequence-break the build.",
            "Two victory conditions: a bootable LFS system, or a full BLFS",
            "daily-driver desktop.",
            "Honest warnings: compiling GCC takes a while, and so does this seed."
        ],
        "web": {
            "theme": "grass",
            "tutorials": [
                {
                    "name": "Complete Player Setup Guide",
                    "description": "Archipelago + Manual Client install AND the LFS build environment, end to end.",
                    "language": "English",
                    "file_name": "lfs_setup_en.md",
                    "link": "lfs-setup/en",
                },
                {
                    "name": "Multiworld Setup Guide",
                    "description": "How to install, join, and troubleshoot this Manual world.",
                    "language": "English",
                    "file_name": "setup_en.md",
                    "link": "setup/en",
                }
            ],
        },
    },
}

# ------------------------------------------------------- validation -------
item_names = {it[0] for it in ITEMS_FINAL}
kind_of = {it[0]: it[1] for it in ITEMS_FINAL}
placed = set()

for region, sections in LOC_SECTIONS:
    for title, place_item, requires in sections:
        if place_item:
            assert place_item in item_names, f"place_item {place_item} not an item ({title})"
            assert place_item not in placed, f"{place_item} placed twice"
            placed.add(place_item)
        if requires:
            for m in re.findall(r"\|([^|]+)\|", requires):
                base = m.split(":")[0].strip()
                assert base in item_names or base in (
                    "Temporary System Complete", "Bootable System"), \
                    f"requires references unknown '{base}' ({title})"

unplaced_prog = [n for n, k, c in ITEMS_FINAL if k in ("prog", "useful") and n not in placed]
assert not unplaced_prog, f"items never placed: {unplaced_prog}"

# every requires target that is an item must be progression
for region, sections in LOC_SECTIONS:
    for title, place_item, requires in sections:
        if requires:
            for m in re.findall(r"\|([^|]+)\|", requires):
                base = m.split(":")[0].strip()
                if base in kind_of:
                    assert kind_of[base] == "prog", \
                        f"'{base}' required but not progression ({title})"
for ev in events_json["data"]:
    for m in re.findall(r"\|([^|]+)\|", ev["requires"]):
        name = m.strip()
        assert kind_of.get(name) == "prog" or name in (
            "Temporary System Complete", "Bootable System"), \
            f"event requires non-progression '{name}'"

# region/event names referenced must exist
region_names = set(regions_json) - {"$schema"}
for region, sections in LOC_SECTIONS:
    assert region in region_names, f"location region '{region}' undefined"
    for _, _, req in sections:
        pass
for ev in events_json["data"]:
    assert ev["region"] in region_names, f"event region '{ev['region']}' undefined"
for rname, rdef in regions_json.items():
    if rname == "$schema":
        continue
    for target in rdef.get("connects_to", []):
        assert target in region_names, f"connects_to '{target}' undefined"

# ------------------------------------------------ dependency graph check ---
# requires -> place_item edges must be acyclic and respect book order
loc_by_name = {e["name"]: e for e in locations}
order_index = {e["name"]: i for i, e in enumerate(locations)}

# item -> location that places it
item_loc = {}
for e in locations:
    for it in e.get("place_item", []):
        item_loc[it] = e["name"]

# For each location, resolve requires to the locations providing those items
# and assert they appear earlier in the file (book) order.
problems = []
for e in locations:
    req = e.get("requires")
    if not req:
        continue
    for m in re.findall(r"\|([^|]+)\|", req):
        base = m.split(":")[0].strip()
        if base in item_loc:
            src = item_loc[base]
            if order_index[src] >= order_index[e["name"]]:
                problems.append(
                    f"{e['name']} requires {base} but {src} is not earlier")
assert not problems, "forward-reference violations:\n" + "\n".join(problems)

os.makedirs(OUT, exist_ok=True)
for fname, obj in [
    ("game.json", game_json),
    ("items.json", items_json),
    ("locations.json", locations_json),
    ("regions.json", regions_json),
    ("events.json", events_json),
    ("categories.json", categories_json),
    ("meta.json", meta_json),
]:
    with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=4, ensure_ascii=False)
        f.write("\n")

prog = sum(1 for _, k, _ in ITEMS_FINAL if k == "prog")
useful = sum(1 for _, k, _ in ITEMS_FINAL if k == "useful")
filler = sum(1 for _, k, _ in ITEMS_FINAL if k == "filler")
print(f"items: {len(ITEMS_FINAL)} ({prog} prog / {useful} useful / {filler} filler)")
print(f"locations: {len(locations)}")
print(f"wrote JSON to {OUT}")
