#!/usr/bin/env python3
"""exchange.py - unicast exchanges of the stick in a usbmon capture, as a timeline.

Lists, between two offsets (seconds from the first stick event in the file):
  * channel writes (a control-out that writes RF6052_REG_MODE_AG, see scanstats.py),
  * frames handed to the stick that are not probe requests ("TX": size, broadcast
    flag, hardware queue - the line is not a proof that the frame reached the air),
  * unicast frames received (length only: the capture keeps the first 32 bytes of
    each transfer, the RX descriptor without the 802.11 header),
  * probe requests sent, counted per line when several fall into the same 10 ms.
Frame types are not captured; sizes are those of the whole frame plus vendor
prefix as the driver wrote them into the TX descriptor.

Usage: python3 -I exchange.py FILE.gz|FILE --from S --to S [--probes] [--limit N]
The offsets are relative to the first stick event of the file; print it with
scanstats.py to align with a wall-clock time from another log.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scanstats as S  # noqa: E402


def main():
    args = sys.argv[1:]
    fn = [a for a in args if not a.startswith('--')][0]
    t_from = float(args[args.index('--from') + 1])
    t_to = float(args[args.index('--to') + 1])
    limit = int(args[args.index('--limit') + 1]) if '--limit' in args else 200
    show_probes = '--probes' in args
    evs = list(S.events(fn))
    if not evs:
        sys.exit('no stick events')
    t0 = evs[0][0]
    a, b = t0 + t_from * 1e6, t0 + t_to * 1e6
    n = collections_lines = 0
    probe_bucket = [None, 0]
    stats = dict(tx_frames=0, rx_uc=0, probes=0, ch=0)

    def flush_probes():
        if probe_bucket[0] is not None:
            print('probe  +%8.3f  x%d' % (probe_bucket[0], probe_bucket[1]))
            probe_bucket[0] = None

    for ts, kind, x in evs:
        if ts < a or ts > b:
            continue
        rel = (ts - t0) / 1e6
        if kind == 'ch':
            flush_probes()
            stats['ch'] += 1
            print('CH     +%8.3f  channel %d' % (rel, x))
        elif kind == 'tx':
            if S.is_probe(x):
                stats['probes'] += 1
                if show_probes:
                    if probe_bucket[0] is None or rel - probe_bucket[0] > 0.01:
                        flush_probes()
                        probe_bucket[0] = rel
                        probe_bucket[1] = 0
                    probe_bucket[1] += 1
            else:
                flush_probes()
                stats['tx_frames'] += 1
                print('TX     +%8.3f  size=%4d  bc=%d  queue=0x%02x' % (rel, x[0], x[1], x[2]))
                n += 1
        else:
            if not (x[1] or x[2]):
                flush_probes()
                stats['rx_uc'] += 1
                print('RXuc   +%8.3f  len=%4d' % (rel, x[0]))
                n += 1
        if n >= limit:
            print('... limit %d lines reached' % limit)
            break
    flush_probes()
    print('in [%g, %g] s: %s' % (t_from, t_to, stats))


if __name__ == '__main__':
    main()
