#!/usr/bin/env python3
"""Count rtl8xxxu register read submissions in usbmon text, plain or gzip.

Use the December 16 analysis's 300 s bins from each file's first timestamp.
Mailbox activity is a proxy for association. Partial bins can be misclassified.
Counts measure requests, not successful replies or distinct channel changes.
For a window ending at a fault, --stop-at takes the exact callback stamp in
the final file. It must occur once. The last bin may then be short.
"""
import argparse
from collections import Counter, defaultdict
import gzip

WRAP = 4096 * 1_000_000
BIN = 300 * 1_000_000


def count(lines, device, stop_at=None):
    bins = defaultdict(Counter)
    first = prev = None
    offset = matches = 0
    for line in lines:
        p = line.split(None, 11)
        if len(p) < 4 or not p[1].isdigit():
            continue
        stamp = int(p[1])
        if first is None:
            first = stamp
        if prev is not None and stamp + WRAP // 2 < prev:
            offset += WRAP
        prev = stamp
        if p[3] != 'Ci:' + device + ':0':
            continue
        if stamp == stop_at and p[2] == 'C':
            matches += 1
        if matches or len(p) < 11 or p[2] != 'S' or p[4:7] != ['s', 'c0', '05']:
            continue
        key = (stamp + offset - first) // BIN
        if p[7] == '0800':
            bins[key]['read4' if p[9] == '0004' else 'other'] += 1
        elif p[7] == '01cc' and p[9] == '0001':
            bins[key]['mailbox'] += 1
    if stop_at is not None and matches != 1:
        raise ValueError(f'expected one callback at {stop_at}, found {matches}')
    totals = defaultdict(Counter)
    for counts in bins.values():
        n = counts['mailbox']
        state = 'associated' if n >= 100 else 'unassociated' if n <= 10 else 'mixed'
        totals[state].update(counts)
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--device', required=True, help='usbmon bus:device, e.g. 1:013')
    parser.add_argument('--stop-at', type=int)
    parser.add_argument('files', nargs='+')
    args = parser.parse_args()
    totals = defaultdict(Counter)
    for i, path in enumerate(args.files):
        stop = args.stop_at if i == len(args.files) - 1 else None
        opener = gzip.open if path.endswith('.gz') else open
        with opener(path, 'rt', errors='replace') as lines:
            result = count(lines, args.device, stop)
            if not result:
                parser.error(f'{path}: no matching reads for {args.device}, check the device number')
            for state, counts in result.items():
                totals[state].update(counts)
    print('state  0800_4B  0800_other  01cc_1B')
    for state in ('associated', 'mixed', 'unassociated', 'all'):
        c = sum(totals.values(), Counter()) if state == 'all' else totals[state]
        print(state, c['read4'], c['other'], c['mailbox'])


if __name__ == '__main__':
    main()
