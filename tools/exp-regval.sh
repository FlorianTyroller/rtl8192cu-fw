#!/bin/sh
# exp-regval.sh - write one value to a MAC register of the healthy stick, keep it
# for SECONDS, then write the original value back. For the register experiments.
#
# SUPERSEDED 2026-12-01: 0x0884 = 0x00000400 did not affect the healthy link (n=1,
# 6 s) and is the driver's own write after a read that returned zero (ERRATA #14);
# the experiment it was written for needs no answer. Kept as the template for a
# provoke-and-restore test with a MAC register; the RF equivalent is exp_modeag.py /
# exp_roundd.py in ~/wedge-captures/20261201-0107-wedge/.
#
# Why: 0x0884 and 0x0E08 read the driver's init values in every healthy dump and
# other values in every wedged dump. Two questions on the healthy stick:
#   1. does traffic stop while the register holds the wedged value?
#   2. does it come back when the driver's value is written back, without a reload?
# (On a wedged stick the second write is the candidate recovery; that is a
# separate experiment, see agent/BACKLOG.md.)
#
# The first write is refused unless the register currently reads EXPECT (given
# as for regwrite.py --expect, hex). The restore is written even if the first
# write was refused (it then writes the value that is already there) and on any
# exit, so a lost SSH session cannot leave the register changed. Nothing here
# reloads the driver: if the stick does not pass traffic afterwards, it is left
# as it is and the playbook applies (evidence first).
#
# Usage (as root): exp-regval.sh TESTSPEC EXPECT RESTORESPEC [SECONDS=120] [LOG=/var/log/wifi-regwrite.log]
#   TESTSPEC    e.g. 0884:4=00000400
#   EXPECT      e.g. 000004D5
#   RESTORESPEC e.g. 0884:4=000004D5
TEST=$1; EXPECT=$2; RESTORE=$3; S=${4:-120}; LOG=${5:-/var/log/wifi-regwrite.log}
RW="python3 -I /home/florian/wedge-tools/regwrite.py --log $LOG"
restore() {
    $RW --write "$RESTORE"
    echo "$(date -Is) exp-regval: restore written ($RESTORE)"
}
trap 'restore' EXIT INT TERM HUP
echo "$(date -Is) exp-regval: writing $TEST (expects $EXPECT), keeping it $S s, then $RESTORE"
logger -t wedge-exp "planned register experiment ($TEST for ${S}s, not a wedge)"
$RW --write "$TEST" --expect "$EXPECT" || { echo "$(date -Is) exp-regval: first write not done"; exit 1; }
sleep "$S"
restore
trap - EXIT INT TERM HUP
