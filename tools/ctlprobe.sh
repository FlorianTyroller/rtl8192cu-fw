#!/bin/sh
# ctlprobe.sh start|stop - a second kprobe for the clock alignment: the completion of every
# control transfer (usb_hcd_giveback_urb with the URB's pipe < 0x40000000), stamped with the
# trace clock. usbmon logs the same completion ("C" line) with its own clock (ktime), so the two
# stamps of one transfer give the offset between the clocks to microseconds. Read-only.
# (A probe on usb_hcd_map_urb_for_dma could not be created: "Device or resource busy".)
T=/sys/kernel/debug/tracing
case "$1" in
start)
    if grep -q 'ag/ctl' $T/kprobe_events 2>/dev/null; then echo "already armed"; exit 1; fi
    echo 1 > $T/tracing_on
    echo 'p:ag/ctl usb_hcd_giveback_urb pipe=+0x30(%r0):x32' > $T/kprobe_events || { echo "probe failed"; exit 1; }
    echo 'pipe < 0x40000000' > $T/events/ag/ctl/filter
    echo 1 > $T/events/ag/ctl/enable
    echo "armed at $(date +'%T'): $(cat $T/kprobe_events | tr '\n' ';') filter: $(cat $T/events/ag/ctl/filter)"
    ;;
stop)
    echo 0 > $T/events/ag/ctl/enable
    echo "-:ag/ctl" > $T/kprobe_events
    echo "stopped at $(date +'%T'); kprobe_events now: [$(cat $T/kprobe_events | tr '\n' ';')] tracing_on=$(cat $T/tracing_on)"
    ;;
esac
