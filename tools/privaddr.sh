#!/bin/sh
# privaddr.sh [SECONDS] - print the address of the driver's rtl8xxxu_priv structure as the running
# kernel passes it to rtl8xxxu_read32 (first argument), through a kprobe that exists for a few
# seconds. Read-only otherwise: the probe is removed and tracing switched off again.
T=/sys/kernel/debug/tracing
N=${1:-2}
ON0=$(cat $T/tracing_on)
if grep -q 'probe_r32' $T/kprobe_events 2>/dev/null; then
    echo "a probe_r32 kprobe already exists; not touching it"
    exit 1
fi
echo > $T/trace
echo 'p:ag/probe_r32 rtl8xxxu_read32 priv=+0(%r0):x32' > $T/kprobe_events
echo "create exit $?: $(cat $T/kprobe_events)"
echo 1 > $T/tracing_on
echo 1 > $T/events/ag/probe_r32/enable
echo "enable exit $?"
sleep "$N"
echo 0 > $T/tracing_on
echo 0 > $T/events/ag/probe_r32/enable 2>&1
echo "disable exit $?"
echo "$N s of rtl8xxxu_read32 calls (first lines):"
grep 'probe_r32:' $T/trace | head -n 10
echo "distinct priv addresses seen: $(grep 'probe_r32:' $T/trace | sed 's/.*priv=//' | sort -u | tr '\n' ' ')"
echo "calls seen: $(grep -c 'probe_r32:' $T/trace)   ring buffer wrapped (per-CPU headers): $(grep -c '^CPU:' $T/trace)"
echo "-:ag/probe_r32" > $T/kprobe_events 2>&1
echo "delete exit $?"
echo "error_log: $(tail -n 3 $T/error_log 2>/dev/null)"
echo "kprobe_events now: [$(cat $T/kprobe_events)] tracing_on now: $(cat $T/tracing_on) (was $ON0)"
