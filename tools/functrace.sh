#!/bin/sh
# functrace.sh [N] - for N seconds, add ftrace's function tracer to the trace: the entry events of
# the driver's register-access functions and their callers (which function each was called from).
# Together with the mutex-waiter events of waitertrace.sh in the same buffer this shows which lock
# a waiting thread was about to take, and in which function.
# Selecting a tracer empties the ring buffer on this kernel (seen 2026-12-02 16:40 and 16:41),
# so run this only right after arming the waiter trace, and never while a trace still to be kept
# is in the buffer: the trace is copied away here before the tracer is set back.
T=/sys/kernel/debug/tracing
N=${1:-60}
S=/home/florian/wedge-tools/spool/waitertrace
FUNCS="rtl8xxxu_read8 rtl8xxxu_read16 rtl8xxxu_read32 rtl8xxxu_write8 rtl8xxxu_write16 rtl8xxxu_write32 rtl8xxxu_writeN rtl8xxxu_read_rfreg rtl8xxxu_write_rfreg rtl8xxxu_gen1_h2c_cmd rtl8xxxu_watchdog_callback rtl8xxxu_config rtl8xxxu_write8_set rtl8xxxu_write8_clear rtl8xxxu_write16_set rtl8xxxu_write16_clear rtl8xxxu_write32_set rtl8xxxu_write32_clear rtl8xxxu_write32_mask rtl8xxxu_refresh_rate_mask rtl8xxxu_update_rate_mask rtl8xxxu_gen1_report_connect rtl8xxxu_gen1_report_rssi rtl8xxxu_update_ra_report rtl8xxxu_c2hcmd_callback"
TRACER0=$(cat $T/current_tracer)
FILTER0=$(cat $T/set_ftrace_filter)
echo "before: tracer=$TRACER0 filter=[$FILTER0] tracing_on=$(cat $T/tracing_on) waiter events so far: $(grep -c 'maw:' $T/trace)"
if [ "$TRACER0" != nop ] || [ -n "$FILTER0" ] && [ "$FILTER0" != "#### all functions enabled ####" ]; then
    echo "ftrace's function tracer is in use by something else; not touching it"; exit 1
fi
mkdir -p $S
MISSING=$(grep -c -E '^('"$(echo $FUNCS | sed 's/ /|/g')"') ' $T/available_filter_functions)
echo "$MISSING of $(echo $FUNCS | wc -w) functions are traceable here"
echo > $T/set_ftrace_filter
for f in $FUNCS; do
    echo $f >> $T/set_ftrace_filter
done
echo "filter set at $(date +'%T.%N'): $(grep -c . $T/set_ftrace_filter) functions"
echo function > $T/current_tracer || { echo "could not select the function tracer"; echo nop > $T/current_tracer; echo > $T/set_ftrace_filter; exit 1; }
echo "start $(date +'%T.%N'): tracing_on=$(cat $T/tracing_on)"
sleep "$N"
echo "end   $(date +'%T.%N')"
cp $T/trace $S/functrace-$(date +%H%M%S).txt
echo nop > $T/current_tracer
echo > $T/set_ftrace_filter
chmod -R a+rX $S
F=$(ls -t $S/functrace-*.txt | head -n 1)
echo "trace of the window saved as $F: $(grep -c ': rtl8xxxu_' $F) function events, $(grep -c 'maw:' $F) waiter events, $(grep -c '^CPU:' $F) per-CPU headers (1 = no wrap)"
echo "function events by caller:"
grep ': rtl8xxxu_' $F | sed 's/.*: //' | sort | uniq -c | sort -rn | head -n 14
echo "after: tracer=$(cat $T/current_tracer) filter=[$(cat $T/set_ftrace_filter)] tracing_on=$(cat $T/tracing_on)"
