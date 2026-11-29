#!/usr/bin/env python3
"""episodes.py - disconnect episodes in wpa_supplicant / kernel / watchdog journals.

An episode starts at a CTRL-EVENT-DISCONNECTED or at a deauth/disassoc frame
received from the AP, and ends at the next CTRL-EVENT-CONNECTED. For each episode
the tool records:
  - how many CTRL-EVENT-BEACON-LOSS events lie in the 120 s before it and how
    many seconds before it the nearest one was,
  - how many "send auth" lines and "authenticated" lines fall inside it
    before the first reload line, and how many successes after it,
  - whether the watchdog's "reloading WiFi driver" line falls inside it, and
    whether that line came within 2 s of the start (the reload caused the
    disconnect, nothing was tested),
  - the minutes since the previous reload line.
Reason codes: 3 = DEAUTH_LEAVING (usually generated locally), 4 = inactivity;
"locally_generated=1" means mac80211 produced the disconnect itself.

Usage: python3 -I episodes.py JOURNAL...
"""
import collections
import re
import sys
import time

PAT = re.compile(r'^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\+\d\d:\d\d .*(CTRL-EVENT-DISCONNECTED bssid=\S+ reason=(\d+)'
                 r'( locally_generated=1)?|CTRL-EVENT-CONNECTED|CTRL-EVENT-BEACON-LOSS|reloading WiFi driver'
                 r'|kernel: wlan0: send auth to|kernel: wlan0: authenticated$|kernel: wlan0: deauthenticated from'
                 r'|kernel: wlan0: disassociated from)')


def load(files):
    ev = []
    for fn in files:
        for line in open(fn, errors='replace'):
            m = PAT.match(line)
            if not m:
                continue
            t = time.mktime(time.strptime(m.group(1), '%Y-%m-%dT%H:%M:%S'))
            s = m.group(2)
            if s.startswith('CTRL-EVENT-DISCONNECTED'):
                k = ('disconnect-local:r' if m.group(4) else 'disconnect-ap:r') + m.group(3)
            elif s == 'CTRL-EVENT-CONNECTED':
                k = 'connected'
            elif s == 'CTRL-EVENT-BEACON-LOSS':
                k = 'beacon-loss'
            elif s.startswith('reloading'):
                k = 'reload'
            elif s.startswith('kernel: wlan0: send auth'):
                k = 'auth-try'
            elif s == 'kernel: wlan0: authenticated':
                k = 'authenticated'
            else:
                k = 'ap-deauth-frame' if 'deauthenticated' in s else 'ap-disassoc-frame'
            ev.append((t, k))
    ev.sort()
    return ev


BL_WINDOW = 120                    # a beacon loss counts for a disconnect within this many seconds


def episodes(ev):
    """One record per disconnect-to-connect episode (see module docstring)."""
    eps = []
    ep = None
    last_reload = None
    losses = []                     # times of CTRL-EVENT-BEACON-LOSS
    for t, k in ev:
        if k == 'reload':
            last_reload = t
        if k == 'beacon-loss':
            losses.append(t)
        if k.startswith('disconnect') or k.startswith('ap-'):
            if ep is None:
                fresh = [x for x in losses if t - BL_WINDOW <= x <= t]
                ep = list((t, [k], 0, None if last_reload is None else t - last_reload, len(fresh),
                               0, 0, None, 0, 0, min(t - x for x in fresh) if fresh else None))
                losses = []
            else:
                ep[1].append(k)
        elif ep is not None:
            if k == 'reload':
                ep[2] += 1
                if ep[7] is None:
                    ep[7] = t - ep[0]           # seconds from the episode start to the first reload
            elif k == 'auth-try':
                ep[5] += 1
                if ep[7] is not None:
                    ep[8] += 1                 # tries after the first reload line
            elif k == 'authenticated':
                ep[6] += 1
                if ep[7] is not None:
                    ep[9] += 1                 # successes after the first reload line
            elif k == 'connected':
                ep.append(t - ep[0])
                eps.append(ep)
                ep = None
    return eps


def main():
    ev = load(sys.argv[1:])
    if not ev:
        sys.exit('no events')
    eps = episodes(ev)
    print('journal span %s -> %s, %d events, %d episodes closed by a later CONNECTED' % (
        time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ev[0][0])),
        time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(ev[-1][0])), len(ev), len(eps)))
    print()
    print('ALL episodes with a CTRL-EVENT-BEACON-LOSS in the %d s before the disconnect:' % BL_WINDOW)
    print('  start            kinds                  since reload  loss before  tries before reload  ok before  ok after  reload after')
    groups = collections.Counter()
    for ep in eps:
        t0, kinds, nrel, since, nloss, tries, oks, dtrel = ep[:8]
        if not nloss:
            continue
        tries_before = tries - ep[8]
        ok_before = oks - ep[9]
        ok_after = ep[9]
        key = ('tries unanswered until the reload' if (tries_before and not ok_before) else
               'reloaded before any auth try' if (dtrel is not None and dtrel <= 2 and not tries_before) else 'other')
        groups[key] += 1
        print('  %s  %-21s %11.0f min %9.0f s %19d %10d %9d %11s' % (
            time.strftime('%m-%d %H:%M:%S', time.localtime(t0)), '+'.join(kinds), (since or -1) / 60.0,
            ep[10] if ep[10] is not None else -1, tries_before, ok_before, ok_after,
            ('%.0f s' % dtrel) if dtrel is not None else '-'))
    for k, v in sorted(groups.items()):
        print('  %d episodes: %s' % (v, k))
    print()
    print('episodes WITHOUT a beacon loss in the %d s before: %d (not listed; in the reload-loop era most of'
          % (BL_WINDOW, sum(1 for ep in eps if not ep[4])))
    print('them the watchdog\'s own reload was the cause, or the reload came at once).')
    print('Note: in this period the watchdog reloaded the driver after 3 failed gateway pings, so "since reload"')
    print('is measured inside that loop, and no episode could show recovery without a reload.')


if __name__ == '__main__':
    main()
