#!/bin/sh
# kptest.sh - do kprobe events record anything on this kernel? Probes for 2 s each on a kernel
# function and on rtl8xxxu_read32, with the tracer switched on throughout. Everything is removed again.
T=/sys/kernel/debug/tracing
ON0=$(cat $T/tracing_on)
for ev in $(cat $T/kprobe_events 2>/dev/null); do
    case "$ev" in *ag/tst*) echo "an ag/tst probe exists: $ev"; exit 1;; esac
done
echo 1 > $T/tracing_on
echo > $T/trace
echo 'p:ag/tst1 usb_hcd_giveback_urb' > $T/kprobe_events
echo "create1 exit $?"
echo 1 > $T/events/ag/tst1/enable
echo "enable1 exit $?"
sleep 2
echo "tst1 lines: $(grep -c 'tst1:' $T/trace)   giveback calls expected: about 60"
echo 0 > $T/events/ag/tst1/enable
echo "disable1 exit $?"
echo '-:ag/tst1' > $T/kprobe_events
echo 'p:ag/tst2 rtl8xxxu_read32' > $T/kprobe_events
echo "create2 exit $?"
echo 1 > $T/events/ag/tst2/enable
echo "enable2 exit $?"
sleep 2
echo "tst2 lines: $(grep -c 'tst2:' $T/trace)   read32 calls expected: about 45"
grep -m3 'tst2:' $T/trace
echo 0 > $T/events/ag/tst2/enable
echo "disable2 exit $?"
echo '-:ag/tst2' > $T/kprobe_events
echo "delete2 exit $?"
echo 0 > $T/tracing_on
echo "error_log: $(tail -n 3 $T/error_log 2>/dev/null)"
echo "kprobe_events now: [$(cat $T/kprobe_events)] tracing_on now: $(cat $T/tracing_on) (was $ON0)"
echo "tracing dir: $(readlink -f $T)"
ls $T/../.. 2>/dev/null | head -n 3
