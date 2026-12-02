#!/bin/sh
# waitertrace.sh start|stop|status - record, for as long as it runs, every call of the kernel's
# __mutex_add_waiter(lock, waiter, list): i.e. every time a thread queues itself on a mutex,
# with the lock's address, stamped with the "global" trace clock (ktime, the clock usbmon's
# stamps also use: usbmon prints the monotonic seconds modulo 4096 and the microseconds).
# A kprobe on a kernel function (works here; kprobes on the rtl8xxxu module's text do not fire
# on this kernel). Read-only apart from the tracefs settings, which are restored by "stop".
T=/sys/kernel/debug/tracing
S=/home/florian/wedge-tools/spool/waitertrace
mkdir -p $S
case "$1" in
start)
    if grep -q 'ag/maw' $T/kprobe_events 2>/dev/null; then echo "already armed"; exit 1; fi
    echo "$(cat $T/buffer_size_kb)" > $S/buffer_size_kb.before
    echo "$(cat $T/trace_clock | grep -o '\[[a-z0-9]*\]')" > $S/trace_clock.before
    echo 0 > $T/tracing_on
    echo 32768 > $T/buffer_size_kb
    echo global > $T/trace_clock
    echo > $T/trace
    echo 'p:ag/maw __mutex_add_waiter lock=%r0:x64 waiter=%r1:x64' > $T/kprobe_events || { echo "probe failed"; exit 1; }
    echo 1 > $T/events/ag/maw/enable
    echo 1 > $T/tracing_on
    echo "armed at $(date +'%T'): $(cat $T/kprobe_events); clock $(cat $T/trace_clock | grep -o '\[[a-z0-9]*\]'); buffer $(cat $T/buffer_size_kb) KiB"
    ;;
status)
    echo "$(date +'%T') tracing_on=$(cat $T/tracing_on) events=$(grep -c 'maw:' $T/trace) $(head -n 4 $T/trace | grep entries)"
    ;;
stop)
    echo 0 > $T/tracing_on
    echo 0 > $T/events/ag/maw/enable
    cp $T/trace $S/maw-trace-$(date +%H%M%S).txt
    echo "-:ag/maw" > $T/kprobe_events
    cat $S/buffer_size_kb.before > $T/buffer_size_kb
    cat $S/trace_clock.before | tr -d '[]' > $T/trace_clock
    chmod -R a+rX $S
    echo "stopped at $(date +'%T'); trace saved in $S: $(ls $S | tr '\n' ' ')"
    echo "events: $(grep -c 'maw:' $S/maw-trace-*.txt | tail -n 1)"
    echo "now: kprobe_events=[$(cat $T/kprobe_events)] clock=$(grep -o '\[[a-z0-9]*\]' $T/trace_clock) buffer=$(cat $T/buffer_size_kb) tracing_on=$(cat $T/tracing_on)"
    ;;
*) echo "usage: $0 start|stop|status";;
esac
