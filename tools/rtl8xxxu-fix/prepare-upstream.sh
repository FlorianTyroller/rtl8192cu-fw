#!/bin/sh
# Apply f7c98e720cad to an independent copy of the Dec 2 v6.18.50 driver.
# Usage: sh prepare-upstream.sh STOCK_DIR COMMIT.patch NEW_DIR
# No network access, compilation, installation or reload.
set -eu
[ "$#" -eq 3 ] || { echo "usage: $0 STOCK_DIR COMMIT.patch NEW_DIR" >&2; exit 2; }
src=$(realpath "$1")
patch=$(realpath "$2")
here=$(dirname "$(realpath "$0")")
rev=f7c98e720cad19d3bcf9b2d90956ef5ea1657227
grep -q "^From $rev " "$patch" || { echo "wrong commit header" >&2; exit 1; }
(
    cd "$src"
    sha256sum -c <<'HASHES'
0ab77a70f05070a7d5b0398056bf7b4ff7f0cd8a15d02fa70df042c4cb3243ea  rtl8xxxu_core.c
8e2ccaeaacde1be5b3c5fa359107ce6c5cbde5f967acfbfa463e5ff62a4646b1  rtl8xxxu_rtl8xxxu.h
HASHES
)
mkdir -- "$3"
cd "$3"
for file in core.c 8188e.c 8188f.c 8192c.c 8192e.c 8192f.c 8710b.c 8723a.c 8723b.c regs.h rtl8xxxu.h; do
    cp "$src/rtl8xxxu_$file" "$file"
done
# Isolate git apply from any enclosing worktree and restrict it to these files.
patch_driver() {
    GIT_CEILING_DIRECTORIES=$(dirname "$PWD") git apply -p6 \
        --include=core.c --include=rtl8xxxu.h "$@" "$patch"
}
patch_driver --check
patch_driver
patch_driver --reverse --check
sha256sum -c <<'HASHES'
b6e6b6a498fff716d9c5a4fac63971b3dee541901957245b3aabe3a8c31ab881  core.c
781935761d4497269096945a098811e3fb2a190c202c5abd36589e7b50d8be65  rtl8xxxu.h
HASHES
cp "$here/Kbuild" .
printf 'Prepared %s for %s. No module built or loaded.\n' "$PWD" "$rev"
