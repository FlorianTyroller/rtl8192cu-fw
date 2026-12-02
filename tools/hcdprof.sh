#!/bin/sh
# hcdprof.sh N - which data path the dwc_otg host controller driver uses on this host.
# Counts, for N seconds, the calls of dwc_otg_hc_write_packet (the slave-mode write of an OUT
# packet into the FIFO) and of dwc_otg_hcd_urb_enqueue (every URB), with ftrace's function tracer
# restricted to these two names. In slave mode the first runs once per OUT packet; with DMA it
# runs for split transactions only (none on a bus without low or full speed devices).
# Nothing else is traced; the tracer state found at the start is restored.
T=/sys/kernel/debug/tracing
N=${1:-5}
[ -r $T/available_filter_functions ] || { echo "no tracefs at $T"; exit 1; }
for f in dwc_otg_hc_write_packet dwc_otg_hcd_urb_enqueue; do
    grep -q "^$f\$" $T/available_filter_functions || { echo "$f is not traceable here"; exit 1; }
done
TRACER0=$(cat $T/current_tracer)
FILTER0=$(cat $T/set_ftrace_filter)
ON0=$(cat $T/tracing_on)
echo "before: tracer=$TRACER0 filter=[$FILTER0] tracing_on=$ON0"
if [ "$TRACER0" != nop ] || [ -n "$FILTER0" ] && [ "$FILTER0" != "#### all functions enabled ####" ]; then
    echo "ftrace is in use by something else; not touching it"
    exit 1
fi
echo 0 > $T/tracing_on
echo > $T/trace
echo dwc_otg_hc_write_packet > $T/set_ftrace_filter
echo dwc_otg_hcd_urb_enqueue >> $T/set_ftrace_filter
echo function > $T/current_tracer
echo "start $(date +%T.%N)"
echo 1 > $T/tracing_on
sleep "$N"
echo 0 > $T/tracing_on
echo "end   $(date +%T.%N)"
echo "dwc_otg_hc_write_packet calls: $(grep -c ': dwc_otg_hc_write_packet <-' $T/trace)"
echo "dwc_otg_hcd_urb_enqueue calls: $(grep -c ': dwc_otg_hcd_urb_enqueue <-' $T/trace)"
echo "ring buffer wrapped (per-CPU headers seen, 1 = no wrap): $(grep -c '^CPU:' $T/trace)"
echo "callers of hc_write_packet:"
grep ': dwc_otg_hc_write_packet <-' $T/trace | sed 's/.*<-//' | sort | uniq -c
echo "first lines:"
head -n 8 $T/trace
echo nop > $T/current_tracer
echo > $T/set_ftrace_filter
echo "after: tracer=$(cat $T/current_tracer) filter=[$(cat $T/set_ftrace_filter)] tracing_on=$(cat $T/tracing_on)"
