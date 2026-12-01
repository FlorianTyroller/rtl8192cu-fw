#!/usr/bin/env python3
"""channelevents.py FILE [FILE ...] - for every RF 0x18 readback that differs from the last write only in
the channel bits ("channel-only" event): the event time, the channel the readback showed, the last write
to 0x0840 before it (time, channel, how long before), and every write to 0x0840 from 1.5 s before to
1.0 s after the event (time offset, RF 0x18 value written). An event explained by lost capture lines
shows a dwell missing from the list: the channel the readback showed was not written in the list, and
the gap between two writes is about a dwell longer than the others.
Output goes to stdout; the caller redirects it."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import readbacks as R    # noqa: E402'

for fn in sys.argv[1:]:
    addr = R.stick_address(fn)
    p = R.Parser(addr)
    tr = R.Tracker()
    writes = []           # (t_cb, rf value)
    events = []
    first = None
    for ln in R.open_any(fn):
        t = p.feed(ln)
        if t is None or t['status'] != 0 or t['kind'] not in ('r', 'w', 'o'):
            continue
        if first is None:
            first = t['t_cb']
        if t['kind'] == 'r' and t['reg'] == 0x08B8 and not t.get('suspect'):
            addr_rf = tr.rf_addr
        ev = tr.step(t)
        if t['kind'] in ('w', 'o') and t['reg'] == 0x0840 and t['value'] is not None and (t['value'] >> 20) & 0xFF == 0x18:
            writes.append((t['t_cb'], t['value'] & R.RF_MASK))
        if ev is not None and ev['kind'] == 'rf' and R.rf_classes(ev) == ['channel']:
            events.append((t['t_cb'], ev['value'] & R.RF_MASK, ev['expected'] & R.RF_MASK, tr.by_index if False else None))
    print('== %s: %d writes of RF 0x18, %d channel-only readbacks' % (os.path.basename(fn), len(writes), len(events)))
    for te, got, exp, _ in events:
        prev = [w for w in writes if w[0] <= te]
        last = prev[-1] if prev else None
        print('  event at +%.3f s: readback showed channel %d; last write before it: %s' % (
            (te - first) / 1e6, got & 0x3FF,
            'channel %d, %.0f ms before' % (last[1] & 0x3FF, (te - last[0]) / 1e3) if last else 'none in this file'))
        row = []
        for tw, v in writes:
            if te - 1500000 <= tw <= te + 1000000:
                row.append('%+.3f:%d' % ((tw - te) / 1e6, v & 0x3FF))
        print('     writes of 0x0840 from -1.5 s to +1.0 s (offset s:channel): ' + '  '.join(row))
