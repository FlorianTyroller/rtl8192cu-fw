#!/bin/sh
# livecode.sh - which register buffer offset does the LOADED rtl8xxxu code use?
# In rtl8xxxu_read32 the buffer address is computed with `add r0, r4, #<offset>` (r4 = priv,
# r0 = &priv->usb_buf) and r0 keeps that value until `mov r0, r8` at +0x74. A kprobe placed ON
# that `mov` sees r0 = &usb_buf and r4 = priv when it fires; r0 - r4 is the offset:
# 404 = the stock module, 416 = the control build. (A probe on the `str` instructions before it
# cannot be armed on this ARM kernel.) Read-only; the probe is removed afterwards.
T=/sys/kernel/debug/tracing
N=${1:-6}
if grep -q 'ag/cod' $T/kprobe_events 2>/dev/null; then
    echo "a ag/cod probe already exists; not touching it"; exit 1
fi
ON0=$(cat $T/tracing_on)
echo 0 > $T/tracing_on
echo > $T/trace
echo 'p:ag/cod rtl8xxxu:rtl8xxxu_read32+0x74 r0=%r0:x64 r4=%r4:x64' > $T/kprobe_events 2>&1 || {
    echo "could not create the probe"; exit 1; }
echo "probe: $(grep ag/cod $T/kprobe_events)"
if ! echo 1 > $T/events/ag/cod/enable 2>/dev/null; then
    echo "could not arm the probe"
else
    echo 1 > $T/tracing_on
    sleep "$N"
    echo 0 > $T/tracing_on
    echo 0 > $T/events/ag/cod/enable
    echo "calls seen: $(grep -c 'cod:' $T/trace)"
    grep 'cod:' $T/trace | head -n 4
    grep 'cod:' $T/trace | python3 -I -c "
import re, sys
d = set()
n = 0
for line in sys.stdin:
    m = re.search(r'r0=0x([0-9a-f]+) r4=0x([0-9a-f]+)', line)
    if m:
        n += 1
        d.add(int(m.group(1), 16) - int(m.group(2), 16))
print('samples: %d; r0 - r4: %s; priv addresses: %d' % (n, sorted(hex(x) for x in d), len(set(re.search(r'r4=0x([0-9a-f]+)', l).group(1) for l in sys.stdin))))
"
fi
echo "-:ag/cod" > $T/kprobe_events
echo "tracing_on now: $(cat $T/tracing_on) (was $ON0); kprobe_events now: [$(cat $T/kprobe_events)]"
