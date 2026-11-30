#!/usr/bin/env python3
"""watchdogstats.py - ping-failure episodes of the Pi's wifi-watchdog, from its journal.

The watchdog pings the gateway through wlan0 about once a minute and logs
"gateway <ip> unreachable (n)" for a failed run and "gateway <ip> reachable
again" for the first good run after failures. While the Ethernet lifeline is
plugged in it only logs (since 2026-11-25), so the episodes show the link
failing and recovering on its own.

Input: `journalctl -u wifi-watchdog -o short-iso` output. Reported:
  * runs and failed runs per hour,
  * every episode (first failure to the next success): start, length in runs,
    minutes, and how it ended (success, or open at the end of the log);
  * how many episodes start in each ten-minute slot of the hour (:00, :10, ...)
    and in each minute, if there are enough of them.
A planned outage (a control) is an episode too; `--skip FROM TO` leaves
episodes out that start inside the given interval ("YYYY-MM-DD HH:MM").

Usage: python3 -I watchdogstats.py JOURNAL [--skip "2026-11-30 03:55" "2026-11-30 05:20"] [--list]
"""
import argparse
import collections
import re
import sys
import time

PAT = re.compile(r'^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)[+-]\d\d:\d\d \S+ wifi-watchdog\[\d+\]: gateway \S+ (unreachable|reachable again) ?(?:\((\d+)\))?')


def load(fn):
    ev = []
    for line in open(fn, errors='replace'):
        m = PAT.match(line)
        if m:
            ev.append((time.mktime(time.strptime(m.group(1), '%Y-%m-%dT%H:%M:%S')), m.group(2), m.group(3)))
    return ev


def episodes(ev, skips):
    """[(start, end, n_fail, open)] with the failures grouped into runs."""
    out, cur, n = [], None, 0
    for t, kind, k in ev:
        if kind == 'unreachable':
            if cur is None:
                cur, n = t, 0
            n += 1
        elif cur is not None:
            out.append((cur, t, n, False))
            cur, n = None, 0
    if cur is not None:
        out.append((cur, ev[-1][0], n, True))
    keep = []
    for ep in out:
        drop = False
        for a, b in skips:
            if a <= ep[0] < b:
                drop = True
        if not drop:
            keep.append(ep)
    return keep


def hms(t):
    return time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(t))


def main():
    ap = argparse.ArgumentParser(description='ping-failure episodes of wifi-watchdog (see module docstring)')
    ap.add_argument('journal')
    ap.add_argument('--skip', nargs='+', default=[], metavar='"YYYY-MM-DD HH:MM"')
    ap.add_argument('--list', action='store_true', help='print every episode')
    a = ap.parse_args()
    skips = []
    for i in range(0, len(a.skip) - 1, 2):
        skips.append((time.mktime(time.strptime(a.skip[i], '%Y-%m-%d %H:%M')),
                      time.mktime(time.strptime(a.skip[i + 1], '%Y-%m-%d %H:%M'))))
    ev = load(a.journal)
    if not ev:
        sys.exit('no watchdog lines found')
    eps = episodes(ev, skips)
    fails = sum(1 for e in ev if e[1] == 'unreachable')
    hours = collections.defaultdict(lambda: [0, 0])
    for t, kind, _ in ev:
        h = t - t % 3600
        hours[h][0 if kind == 'unreachable' else 1] += 1
    print('log %s -> %s: %d failed runs, %d "reachable again" lines' % (hms(ev[0][0]), hms(ev[-1][0]), fails,
                                                                        sum(1 for e in ev if e[1] != 'unreachable')))
    print('failed runs per hour (hour start: failed runs):')
    for h in sorted(hours):
        print('  %s  %3d' % (time.strftime('%m-%d %H:00', time.localtime(h)), hours[h][0]))
    closed = [e for e in eps if not e[3]]
    print('\nepisodes (one failed run after another): %d, of which %d ended with a success; %d left out by --skip'
          % (len(eps), len(closed), len(episodes(ev, [])) - len(eps)))
    if closed:
        lens = sorted(e[2] for e in closed)
        durs = sorted(e[1] - e[0] for e in closed)
        print('failed runs per episode: min %d, median %d, max %d; length in minutes: min %.0f, median %.0f, max %.0f'
              % (lens[0], lens[len(lens) // 2], lens[-1], durs[0] / 60.0, durs[len(durs) // 2] / 60.0, durs[-1] / 60.0))
    slot = collections.Counter(time.strftime('%M', time.localtime(e[0]))[:1] + '0' for e in eps)
    print('episode starts by ten-minute slot of the hour: '
          + '  '.join(':%s %d' % (s, slot[s]) for s in sorted(slot)))
    mins = collections.Counter(time.strftime('%H:%M', time.localtime(e[0])) for e in eps)
    print('most common start minutes: ' + '  '.join('%s x%d' % (m, c) for m, c in mins.most_common(12)))
    if a.list:
        print()
        for s, e, n, is_open in eps:
            print('  %s  %3d failed runs  %5.1f min  %s' % (hms(s), n, (e - s) / 60.0, 'OPEN' if is_open else ''))


if __name__ == '__main__':
    main()
