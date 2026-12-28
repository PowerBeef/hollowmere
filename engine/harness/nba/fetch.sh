#!/bin/sh
# SPDX-License-Identifier: MIT
# fetch.sh DIR: the sources of the accurate emulator and its BIOS into DIR, at
# fixed commits, so that a timing never moves because an emulator did.
#   NanoBoyAdvance   GPL-3.0-or-later: fetched for the test tool, not part of
#                    this repository. (Its development has moved to Codeberg;
#                    the GitHub copy keeps this commit.)
#   Cult-of-GBA BIOS MIT: an open replacement for Nintendo's, which cannot be
#                    given away. Its copy and wait calls may take a different
#                    time than a console's.
set -e
get() {     # get NAME URL COMMIT
    if [ "$(git -C "$1" rev-parse HEAD 2>/dev/null)" = "$3" ]; then return; fi
    rm -rf "$1"
    git init -q "$1"
    git -C "$1" fetch -q --depth 1 "$2" "$3"
    git -C "$1" -c advice.detachedHead=false checkout -q FETCH_HEAD
}
mkdir -p "$1"
cd "$1"
get NanoBoyAdvance https://github.com/nba-emu/NanoBoyAdvance.git 55b5cf0ae3d929582ac5bfd486558173502b8354
get BIOS https://github.com/Cult-of-GBA/BIOS.git 61158c3ca38e5742425c65ae3d7080c02f59df57
