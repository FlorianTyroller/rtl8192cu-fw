#!/usr/bin/env python3
"""readbacks.py - register reads that return something else than what was last written.

Why: on 2026-12-01 the stick's link died after the driver's read of RF6052_REG_MODE_AG
came back with bits 14, 16, 17 set and the driver wrote that value back
(analysis/wedge.md, Dec 1 section). rtl8xxxu reads a fixed set of baseband registers at
every channel change and writes each of them back with one field changed:
  rtl8xxxu_gen1_set_tx_power (rtl8xxxu_core.c:1463-1589): 0x0E08, 0x086C twice, 0x0838
  rtl8xxxu_gen1_config_channel (:1208-1328): 0x0603 (1 byte), 0x0440, 0x0800, 0x0900,
      0x0884, and RF6052_REG_MODE_AG twice through rtl8xxxu_read_rfreg (:869-907):
      read 0x0824, three writes to 0x0824, read 0x0820, then 0x08B8
      (REG_HSPI_XA_READBACK), because 0x0820 reads with FPGA0_HSSI_PARM1_PI.
No software but the driver (and the tools of this repo, which log their writes) is
known to write these registers. So a read must return the bytes of the last
control-out write to it, and 0x08B8 must read 0x00100000 | the last value written to
the RF register whose address the 0x0824 write carried in bits 23-29
(FPGA0_HSSI_PARM2_ADDR_SHIFT) when bit 31 (FPGA0_HSSI_PARM2_EDGE_READ) rose - that is
the form of every readback seen so far (the RF value in bits 0-19, a 1 in bit 20).
A read that does not is reported as an EVENT with the transfers around it.

For every read of these registers the tool also notes how long before it the driver's
H2C mailbox code ended (its 1-byte read of REG_HMTFR 0x01CC and its write to a
REG_HMBOX register 0x01D0-0x01DC, rtl8xxxu_gen1_h2c_cmd, rtl8xxxu_core.c:952-999, run
from the rate-adaptation work item every ~2.07 s, rtl8xxxu_watchdog_callback,
:7423-7448, in another kernel context), and whether another control transfer was in
flight at the same time ("overlap": a submit logged before another transfer's callback).

It never opens the stick: it only reads usbmon text captures.

Usage: python3 -I readbacks.py [--context N] [--max N] [--quiet] [--carry] FILE [FILE ...]
       python3 -I readbacks.py --follow [--capture FILE] [--log FILE] [--poll S] [--interval S]
Files are read in the given order; times are seconds from the stick's first control
transfer of each file. The register state is kept within a file, cleared when a
firmware download is seen, and carried from one file to the next only with --carry.
"""
import argparse
import collections
import gzip
import os
import re
import sys
import time

WRAP_US = 4096 * 1000000

VENDOR_REQ = '05'
LSSI = (0x0840, 0x0844)
HSSI_PARM1 = 0x0820
HSSI_PARM2 = 0x0824
HSPI_RB = (0x08B8, 0x08BC)
LSSI_RB = 0x08A0                      # REG_FPGA0_XA_LSSI_READBACK
RF_CHECKED = 0x18                     # only RF6052_REG_MODE_AG is compared: other RF registers are read
                                      # by the tools only, and several do not read back as written
CUT_0824 = (0x00390004, 0x8C390004)   # a read of 0x0824 that finds these "expected": an HSPI sequence
                                      # was cut (capture lines lost, or another reader's sequence)
HSSI_PARM1_INIT = 0x01000100          # {0x820, 0x01000100}, rtl8xxxu_core.c:124: the only write to 0x0820
EDGE_READ = 1 << 31
ADDR_SHIFT = 23
RF_TAG = 0x00100000
RF_MASK = 0xFFFFF
HMTFR = 0x01CC
REG_BW_OPMODE, REG_RESPONSE_RATE_SET = 0x0603, 0x0440
HMBOX_LO, HMBOX_HI = 0x01D0, 0x01E7      # REG_HMBOX_0 .. REG_HMBOX_EXT_3
LOGGER_REG = 0x01C4                       # wifi-calmond's heartbeat read
BLOCK_WLEN = 64                           # from this wLength up a control-out is a writeN block

# Registers the driver reads before writing them back (read-modify-write) in
# rtl8xxxu_config(); 0x0820 and 0x08B8 are read in the same call and never written.
RMW_READ = {0x0603, 0x0440, 0x0800, 0x0900, 0x0884, 0x0E08, 0x086C, 0x0838, 0x0824}
CFG_WRITE = {0x0E08, 0x086C, 0x0838, 0x0E00, 0x0830, 0x0E04, 0x0834, 0x0E10, 0x083C,
             0x0E14, 0x0848, 0x0E18, 0x084C, 0x0E1C, 0x0C90, 0x0C91, 0x0C92, 0x0868,
             0x0C98, 0x0C99, 0x0C9A, 0x0603, 0x0800, 0x0900, 0x0884, 0x0824, 0x0840,
             0x0515, 0x0517, 0x063C, 0x063E}
CONF_AHEAD, CONF_AHEAD_US = 8, 10000   # the driver's next step after a wrong read of config(): looked for in this many
                                    #   transactions and microseconds (Dec 1 00:13:42: the write of RF 0x18 came 4.2 ms later)
RMW_AHEAD = 3            # a read followed by a write to the same register within
RMW_AHEAD_US = 2000      #   these transfers and microseconds is the driver's RMW read
CHAIN_GAP_US = 5000      # config transfers closer than this belong to one config() call
SUSPECT_US = 2000        # a control transfer longer than this is taken as a mis-paired callback
LOOKAHEAD = 8            # transactions kept back until the look-ahead is known (CONF_AHEAD for the driver's next step)

H2C_BUCKETS_US = (250, 500, 1000, 2000, 5000, 10000, 10 ** 9)
GAP_BUCKETS_US = (100, 300, 1000, 3000, 10 ** 9)     # µs between the previous transfer's callback and a read's submit


def rf_classes(ev):
    """Which fields of an RF readback event differ from the expectation."""
    d = ev['value'] ^ ev['expected']
    out = []
    if d & 0x3FF:
        out.append('channel')
    if d & 0xC00:
        out.append('bw')
    if d & 0xFF000:
        out.append('bits12-19')
    if ev['value'] >> 20 != RF_TAG >> 20:
        out.append('bits20-31')
    return out or ['other']

EVENT_KINDS = ("rf", "mac", "rf-tag", "ro", "cut", "unconfirmed", "unused")


def open_any(fn):
    return gzip.open(fn, 'rt') if fn.endswith('.gz') else open(fn, 'r')


_CTRL_RE = re.compile(r'^\S+ \d+ S C[io]:(\d+:\d+):0 s (?:c0|40) 05 ', re.M)


def stick_address(fn):
    """'bus:address' of the stick: the device with Realtek vendor control transfers."""
    with open_any(fn) as f:
        m = _CTRL_RE.search(f.read(8000000))
    return m.group(1) if m else None


def le_value(groups):
    """usbmon data groups (bytes in memory order) as a little-endian integer."""
    try:
        return int.from_bytes(bytes.fromhex(''.join(groups)), 'little')
    except ValueError:
        return None


class Parser:
    """Turns usbmon text lines into the stick's control transactions, one at a time."""

    def __init__(self, addr):
        self.ci, self.co = ' Ci:' + addr + ':0 ', ' Co:' + addr + ':0 '
        self.pending = {}
        self.off = 0
        self.prev = 0
        self.lost = collections.Counter()     # lines the capture lost (usbmon drops events: 1s/text_lost)

    def feed(self, line):
        """One capture line -> a finished transaction (dict) or None.

        t_sub, t_cb   stamp of submit and callback, unwrapped, µs
        tag           URB address as usbmon prints it
        kind          'r' control-in, 'w' control-out with data, 'o' control-out
                      without data, 'x' a control transfer that is not a vendor
                      register transfer
        reg, wlen     wValue and wLength of the vendor request
        status        usbmon callback status (0 = ok)
        value, nbytes little-endian data and its length (reads: what came back)
        overlap       another control transfer was in flight at the same time
        suspect       the callback came more than SUSPECT_US after the submit: most likely not
                      this transfer's callback (capture lines lost); reads are not judged
        """
        if self.ci not in line and self.co not in line:
            return None
        p = line.split()
        if len(p) < 6:
            return None
        try:
            ts = int(p[1])
        except ValueError:
            return None
        if self.prev and ts + (1 << 31) < self.prev:
            self.off += WRAP_US
        self.prev = ts
        ts += self.off
        tag, typ = p[0], p[2]
        if typ == 'S' and len(p) > 6 and p[4] == 's':
            stale = None
            if tag in self.pending:                    # the callback line of the earlier transfer was lost
                stale = self._finish(self.pending.pop(tag), ts, 0, None, None)
                stale['nocb'] = True
                self.lost['callback'] += 1
            try:
                reg, wlen = int(p[7], 16), int(p[9], 16)
            except (ValueError, IndexError):
                return None
            vendor = p[6] == VENDOR_REQ and p[5] in ('c0', '40')
            groups = p[12:] if len(p) > 12 and p[11] == '=' else []
            t = dict(t_sub=ts, tag=tag, reg=reg if vendor else None, wlen=wlen,
                     kind=('r' if p[5] == 'c0' else 'w') if vendor else 'x',
                     in_data=le_value(groups) if groups else None,
                     in_n=sum(len(g) for g in groups) // 2,      # bytes printed, not bits set in the value
                     overlap=False)
            for q in self.pending.values():
                q['overlap'] = True
            t['overlap'] = bool(self.pending)
            self.pending[tag] = t
            return stale
        if typ == 'C':
            if tag not in self.pending:                # the submit line was lost
                self.lost['submit'] += 1
                return None
            t = self.pending.pop(tag)
            try:
                status, length = int(p[4]), int(p[5])
            except ValueError:
                return None
            data = le_value(p[7:]) if len(p) > 7 and p[6] == '=' else None
            return self._finish(t, ts, status, length, data)
        return None

    def _finish(self, t, ts, status, length, data):
        if t['kind'] == 'w':
            t['kind'] = 'w' if t['in_data'] is not None else 'o'
            t['value'], t['nbytes'] = t['in_data'], t['in_n']
        else:
            t['value'], t['nbytes'] = data, (length if data is not None else 0)
        del t['in_data'], t['in_n']
        t.update(t_cb=ts, status=status, length=length if length is not None else 0, nocb=False)
        # A callback more than SUSPECT_US after its submit is not believed to be this transfer's:
        # when the capture lost the callback line and the lines after it, the next callback of
        # the same tag (the driver reuses one URB address) lands here, and the read would seem
        # to return another register's value after several milliseconds.
        t['suspect'] = ts - t['t_sub'] > SUSPECT_US
        return t


class Tracker:
    """Shadow of what was last written on the bus; flags reads that differ from it."""

    def __init__(self):
        self.clear()

    def clear(self):
        self.shadow = {}        # byte address -> last byte written
        self.rf = {}            # RF address -> last 20-bit value written through a LSSI register
        self.rf_addr = None     # RF address of the HSPI read in progress
        self.edge = 0           # FPGA0_HSSI_PARM2_EDGE_READ as last written to 0x0824
        self.ro = {}            # read-only register -> last value read

    def step(self, t):
        """Fold one transaction in; return an event dict for a read that differs, else None."""
        if t['kind'] in ('w', 'o') and t['status'] == 0:
            v, n, reg = t['value'], t['nbytes'], t['reg']
            for i in range(n):
                self.shadow[reg + i] = (v >> (8 * i)) & 0xFF
            if reg in LSSI and n == 4:
                self.rf[(v >> 20) & 0xFF] = v & RF_MASK
            elif reg == HSSI_PARM2 and n == 4:
                if v & EDGE_READ and not self.edge:
                    self.rf_addr = (v >> ADDR_SHIFT) & 0x7F
                self.edge = 1 if v & EDGE_READ else 0
            return None
        if t['kind'] != 'r' or t['status'] != 0 or t['value'] is None or t.get('suspect'):
            return None
        reg, v, n = t['reg'], t['value'], t['nbytes']
        if reg == HSSI_PARM1 and n == 4:
            old = self.ro.get(reg)
            self.ro[reg] = v
            if old is not None and old != v:
                return dict(kind='ro', value=v, expected=old)
            return None
        if reg in HSPI_RB and n == 4:
            addr, self.rf_addr = self.rf_addr, None
            if addr != RF_CHECKED:         # not the last step of a read of RF 0x18 (a dump, another RF register)
                return None
            if v >> 20 != RF_TAG >> 20 and addr not in self.rf:
                return dict(kind='rf-tag', value=v, addr=addr, expected=RF_TAG)
            if addr in self.rf and v != RF_TAG | self.rf[addr]:
                return dict(kind='rf', value=v, addr=addr, expected=RF_TAG | self.rf[addr],
                            tag_bad=bool(v >> 20 != RF_TAG >> 20))
            return None
        if reg in RMW_READ and n in (1, 2, 4):
            exp = [self.shadow.get(reg + i) for i in range(n)]
            if None in exp:
                return None
            e = sum(b << (8 * i) for i, b in enumerate(exp))
            if v != e:
                return dict(kind='mac', value=v, expected=e)
        return None


def is_config(t, ahead, behind=None):
    """Is t part of rtl8xxxu_config() (set_tx_power + config_channel)? `behind`: the transfer before t."""
    if t['status'] != 0 or t['reg'] is None:
        return False
    if t['kind'] in ('w', 'o'):
        return t['reg'] in CFG_WRITE
    if t['kind'] != 'r':
        return False
    reg = t['reg']
    if reg == HSSI_PARM1 or reg in HSPI_RB:
        return True
    if reg == LSSI_RB:
        # REG_FPGA0_XA_LSSI_READBACK: the driver reads it instead of 0x08B8 when its read of
        # 0x0820 came back without FPGA0_HSSI_PARM1_PI (rtl8xxxu_core.c:895-899)
        return bool(behind) and behind['kind'] == 'r' and behind['reg'] == HSSI_PARM1 \
            and t['t_sub'] >= behind['t_cb']
    if reg == REG_RESPONSE_RATE_SET and ahead:
        # read at the start of config_channel; written there only for 40 MHz
        u = ahead[0]
        if u['kind'] in ('w', 'o') and u['reg'] == REG_BW_OPMODE and u['t_sub'] - t['t_cb'] <= RMW_AHEAD_US:
            return True
    if reg in RMW_READ:
        for u in ahead[:RMW_AHEAD]:
            if u['kind'] in ('w', 'o') and u['reg'] == reg:
                return u['t_sub'] - t['t_cb'] <= RMW_AHEAD_US
    return False


def is_h2c(t):
    if t['status'] != 0 or t['reg'] is None:
        return False
    if t['kind'] == 'r':
        return t['reg'] == HMTFR and t['nbytes'] == 1
    return t['kind'] in ('w', 'o') and HMBOX_LO <= t['reg'] <= HMBOX_HI


def category(t):
    if t['status'] != 0:
        return 'error'
    if t['kind'] == 'x':
        return 'usb-core'
    if is_h2c(t):
        return 'h2c'
    if t['kind'] == 'r' and t['reg'] == LOGGER_REG:
        return 'logger'
    if t.get('cfg'):
        return 'config'
    return 'other'


def bucket(since):
    """Index of the H2C_BUCKETS_US bucket for a time since the last H2C transfer."""
    if since is None:
        return 'none'
    for b in H2C_BUCKETS_US:
        if since < b:
            return b
    return H2C_BUCKETS_US[-1]


def bucket_gap(gap):
    """Index of the GAP_BUCKETS_US bucket for a time since the previous transfer ended."""
    for b in GAP_BUCKETS_US:
        if gap < b:
            return b
    return GAP_BUCKETS_US[-1]


class Stream:
    """Feeds transactions, in order, through the classifier and the tracker.

    A transaction is finalised LOOKAHEAD transactions later, when it is known whether
    it is the driver's read-modify-write. An event is delivered to `emit(record,
    stream)` once `context` further transactions are known. `counts`, `hist` and
    `hist_bad` are the cumulative statistics (see summary()).
    """

    def __init__(self, tracker=None, context=8, emit=None):
        self.tracker = tracker or Tracker()
        self.context = context
        self.emit = emit
        self.tail = []                              # not yet finalised
        self.recent = collections.deque(maxlen=context + 1)
        self.pending = []                           # events waiting for their context
        self.index = 0
        self.window = None                          # the config() call in progress
        self.trailing = []                          # other transfers after its last config transfer
        self.last_h2c_cb = None
        self.counts = collections.Counter()
        self.hist = collections.Counter()
        self.hist_bad = collections.Counter()
        self.gap_hist = collections.Counter()
        self.gap_hist_bad = collections.Counter()
        self.last_cb = None
        self.t0 = None                           # callback stamp of the first transaction
        self.events = []

    def push(self, t):
        self.tail.append(t)
        while len(self.tail) > LOOKAHEAD:
            self._finalise(self.tail.pop(0))
        self._drain()

    def flush(self):
        """End of input: finalise what is left."""
        while self.tail:
            self._finalise(self.tail.pop(0))
        self._drain()
        for rec in self.pending:
            self.emit(rec, self)
        self.pending = []
        self.close_window()

    def close_window(self):
        win, self.window = self.window, None
        self.trailing = []
        if win is None:
            return
        self.counts['windows'] += 1
        if win['inside']:
            self.counts['windows_foreign'] += 1
            if any(k.startswith('h2c') for k in win['inside']):
                self.counts['windows_h2c'] += 1

    def in_driver_chain(self, t):
        """Is t the driver's transfer right after one of its config() transfers?

        The driver reuses one URB address for its consecutive transfers (so the capture shows the same
        tag) and submits the next one within a millisecond after the previous one's callback. A read
        of the driver whose write-back line was lost is not recognised as config() by is_config();
        this finds it by its predecessor, up to 3 ms back (the lines of up to six of its transfers
        were lost before one such read, Dec 2 11:29). Transfers of the register watcher (through
        usbfs, their own URBs) have another tag.
        """
        behind = self.recent[-1] if self.recent else None
        return bool(behind and behind.get('cfg') and behind['tag'] == t['tag'] and 0 <= t['t_sub'] - behind['t_cb'] <= 3000)

    def _finalise(self, t):
        t['cfg'] = is_config(t, self.tail, self.recent[-1] if self.recent else None)
        t['cat'] = category(t)
        t['i'] = self.index
        t['dur'] = t['t_cb'] - t['t_sub']
        if self.t0 is None:
            self.t0 = t['t_cb']
        self.index += 1
        c = self.counts
        c['txn'] += 1
        c[t['cat']] += 1
        if t['overlap']:
            c['overlap'] += 1
            if not t['cfg']:
                c['overlap_foreign'] += 1
        if t.get('suspect'):
            c['suspect'] += 1
        if t['cat'] == 'h2c':
            c['h2c_' + ('check' if t['kind'] == 'r' else 'box')] += 1
        if t.get('nocb'):
            # The callback line is missing from the capture. The driver holds one mutex over
            # every register transfer (priv->usb_buf_mutex), so the next transfer proves that
            # this one ended; a write is taken as delivered, a read has no value and is dropped.
            c['lost_callback'] += 1
            if t['kind'] in ('w', 'o'):
                self.tracker.step(t)
            self.last_cb = t['t_cb']
            return
        if t['kind'] in ('w', 'o') and t['wlen'] >= BLOCK_WLEN:
            self.tracker.clear()
            c['state_cleared'] += 1
        ev = self.tracker.step(t)
        watched = (t['kind'] == 'r' and t['status'] == 0 and t['cfg']
                   and t['reg'] in RMW_READ | set(HSPI_RB) | {HSSI_PARM1})
        since = None if self.last_h2c_cb is None else t['t_sub'] - self.last_h2c_cb
        win = self.window
        if t['cfg']:
            if win is None or t['t_sub'] - win['end'] > CHAIN_GAP_US:
                self.close_window()
                win = self.window = dict(end=t['t_cb'], n=0, inside=collections.Counter())
            for f in self.trailing:
                win['inside'][f['cat'] + ':' + ('%04X' % f['reg'] if f['reg'] is not None else '-')] += 1
            self.trailing = []
            win['end'] = max(win['end'], t['t_cb'])
            win['n'] += 1
        elif win is not None:
            if t['t_sub'] - win['end'] > CHAIN_GAP_US:
                self.close_window()
            else:
                self.trailing.append(t)
                win = None
        if ev is not None:
            if ev['kind'] == 'mac' and t['reg'] == HSSI_PARM2 and ev['expected'] in CUT_0824:
                ev['kind'] = 'cut'               # the shadow is out of step, not the register
            elif ev['kind'] in ('rf', 'mac', 'ro') \
                    and rf_classes(ev) != ['channel'] and not (ev['kind'] == 'ro' and ev['value'] == HSSI_PARM1_INIT):
                # (a read of 0x0820 that returns the init value again after a wrong one is not a wrong read)
                # A differing read counts only when the driver's next step shows it used the wrong
                # value (a lost callback line makes a read return a later transfer's). Until Dec 2
                # evening this was applied inside config() only; outside it the first read of a
                # channel change (0x0800) was twice paired with the callback of the fourth transfer
                # after it, the read of 0x0884, and counted as a wrong read with a flight of 1.2-1.7 ms
                # (once on each module; the lines of its next step were missing both times).
                ev['conf'] = confirmation(t, ev, self.tail)
                if ev['conf'] is not True:
                    ev['kind'] = 'unconfirmed' if ev['conf'] is None else 'unused'
            self._event(t, ev, since, watched, bool(self.window))
        if watched:
            bad = ev is not None and ev['kind'] in ('rf', 'mac') and rf_classes(ev) != ['channel']
            self.hist[bucket(since)] += 1
            g = 'none' if self.last_cb is None else bucket_gap(t['t_sub'] - self.last_cb)
            self.gap_hist[g] += 1
            if bad:
                self.hist_bad[bucket(since)] += 1
                self.gap_hist_bad[g] += 1
                if ev['kind'] == 'rf':            # the totals are kept in _event(); here only the kind
                    self.counts['bad_' + '_'.join(rf_classes(ev))] += 1
        if is_h2c(t):
            self.last_h2c_cb = t['t_cb']
        self.last_cb = t['t_cb']
        self.recent.append(t)

    def _event(self, t, ev, since, watched, in_window):
        c = self.counts
        k = ev['kind']
        c['event_' + k] += 1
        if k == 'rf':
            if rf_classes(ev) != ['channel']:
                c['bad_rf'] += 1
                c['bad_in_config' if watched else 'bad_outside_config'] += 1
            else:
                c['bad_channel'] += 1      # another channel than last written: lost capture lines make these
        elif k == 'mac':
            c['bad_mac'] += 1
            c['bad_in_config' if watched else 'bad_outside_config'] += 1
        elif k == 'ro' and t['value'] != HSSI_PARM1_INIT:
            c['bad_ro'] += 1               # 0x0820 read something else than the value the driver wrote at init
            c['bad_in_config' if watched else 'bad_outside_config'] += 1
        elif k == 'cut':
            c['bad_cut'] += 1             # the shadow is out of step, not the register
        elif k in ('unconfirmed', 'unused'):
            c['bad_' + k] += 1            # a differing read of the driver that its next step does not confirm
        near = [self.window['inside'].copy() if self.window is not None else collections.Counter()]
        for f in self.trailing:
            near[0][f['cat'] + ':' + ('%04X' % f['reg'] if f['reg'] is not None else '-')] += 1
        self.pending.append(dict(ev=ev, t=t, since_h2c=since, in_window=in_window or bool(self.trailing),
                                 inside=near[0], before=list(self.recent)))

    def _drain(self):
        keep = []
        for rec in self.pending:
            after = [u for u in self.recent if u['i'] > rec['t']['i']]
            if len(after) >= self.context:
                rec['after'] = after
                if rec['ev']['kind'] == 'unconfirmed':
                    # Is the rest of the driver's channel change in the capture? When usbmon dropped a burst of
                    # lines, the next transfer of a channel change comes with the next call (75 ms or later).
                    nxt = next((u for u in after if u.get('cfg')), None)
                    rec['gap_ms'] = None if nxt is None else (nxt['t_sub'] - rec['t']['t_cb']) / 1000.0
                    if rec['gap_ms'] is None or rec['gap_ms'] > 5:
                        self.counts['unconfirmed_gap'] += 1
                self.emit(rec, self)
            else:
                keep.append(rec)
        self.pending = keep


def fmt(t):
    reg = '----' if t['reg'] is None else '%04X' % t['reg']
    if t['kind'] == 'r':
        return 'read  %s %d = %s' % (reg, t['nbytes'], '-' if t['value'] is None else '%0*X' % (2 * max(t['nbytes'], 1), t['value']))
    if t['kind'] == 'w':
        return 'write %s %d = %0*X' % (reg, t['nbytes'], 2 * max(t['nbytes'], 1), t['value'])
    return '%-5s %s' % ('out' if t['kind'] == 'o' else 'ctrl', reg)


def line(t, t0):
    return '   %+9.3f ms  %-8s %-30s %4.0f µs  %s%s%s' % (
        (t['t_cb'] - t0) / 1000.0, t['tag'], fmt(t), t['dur'] / 1.0,
        'cfg ' if t['cfg'] else '', 'OVERLAP ' if t['overlap'] else '',
        ('status %d ' % t['status']) if t['status'] else '')


def confirmation(t, ev, tail):
    """Does the driver's next step show that it used the wrong value it was just logged?

    A wrong read inside config() counts only when the driver demonstrably acted on it (the rule the
    Dec 1 record applied by hand). When the capture loses a callback line, the next callback of the
    same URB address is paired with that submit, and a read then seems to return the data of a later
    transfer; the driver's real next step is missing from the capture or shows the expected value.
    Returns True (the driver's next step carries the wrong value), False (it carries the expected
    value) or None (the next step is not in the capture, or the wrong value cannot show in it).

    tail: the transactions that follow t, in time order (the stream's look-ahead).
    """
    V, E, R = ev['value'], ev['expected'], t['reg']
    nxt = [u for u in tail if u['t_sub'] - t['t_cb'] <= CONF_AHEAD_US][:CONF_AHEAD]

    def first_write(reg):
        for u in nxt:
            if u['kind'] == 'w' and u['reg'] == reg:
                return u
        return None

    if ev['kind'] == 'rf':                      # a read of the HSPI or LSSI readback register
        u = first_write(LSSI[0])
        if u is None:
            return None
        w = u['value'] & RF_MASK
        hi = ~0x3FF & RF_MASK                   # the RF value without the channel bits
        if (w & hi) == (V & hi):
            return (w & hi) != (E & hi)         # the written word carries the wrong bits (or both agree: no evidence)
        return False if (w & hi) == (E & hi) else None
    if ev['kind'] == 'ro':                      # 0x0820 read something else than the value written at init
        pi = 1 << 8                             # FPGA0_HSSI_PARM1_PI: with it clear the driver reads 0x08A0
        if V & pi:
            return None                         # the driver takes the same path as with the expected value
        for u in [u for u in nxt if u['t_sub'] - t['t_cb'] <= 3000][:4]:
            if u['kind'] == 'r' and u['reg'] == LSSI_RB:
                return True
            if u['kind'] == 'r' and u['reg'] in HSPI_RB:
                return False
        return None
    u = first_write(R)                          # a register the driver reads and writes back with one field changed
    if u is None:
        return None
    keep, orr = {0x0884: (0xFFFFFFFF, 1 << 10), 0x0603: (0xFF, 1 << 2), 0x0800: (~1 & 0xFFFFFFFF, 0),
                 0x0E08: (0xFFFF00FF, 0)}.get(R, (0xFFFFFFFF, 0))
    wv, we = (V & keep) | orr, (E & keep) | orr          # what the driver writes from the wrong / the expected value
    if (u['value'] & keep) == wv:
        return wv != we
    return False if (u['value'] & keep) == we else None


def event_text(rec, t0=0):
    t, ev = rec['t'], rec['ev']
    k = ev['kind']
    te = (t['t_cb'] - t0) / 1e6
    if k == 'rf':
        if rf_classes(ev) == ['channel']:
            head = ('NOTE   %12.6f s  stamp %d  read %04X = %08X  another channel than last written (%05X): lost capture '
                    'lines make these; not a wrong read' % (te, t['t_cb'] % WRAP_US, t['reg'], ev['value'], ev['expected'] & RF_MASK))
        else:
            head = 'EVENT %12.6f s  stamp %d  read %04X = %08X  expected %08X (RF 0x%02X as last written: %05X)' % (
                te, t['t_cb'] % WRAP_US, t['reg'], ev['value'], ev['expected'], ev['addr'], ev['expected'] & RF_MASK)
    elif k == 'rf-tag':
        head = 'EVENT %12.6f s  stamp %d  read %04X = %08X  bits 20-31 are not 0x001' % (
            te, t['t_cb'] % WRAP_US, t['reg'], ev['value'])
    elif k == 'mac':
        w = 2 * max(t['nbytes'], 1)
        head = 'EVENT %12.6f s  stamp %d  read %04X = %0*X  expected %0*X (as last written)' % (
            te, t['t_cb'] % WRAP_US, t['reg'], w, ev['value'], w, ev['expected'])
    elif k == 'cut':
        head = 'NOTE   %12.6f s  stamp %d  read %04X = %08X  last write seen %08X: an HSPI sequence was cut (lost lines, or another reader\'s)' % (
            te, t['t_cb'] % WRAP_US, t['reg'], ev['value'], ev['expected'])
    elif k == 'unused':
        head = ('NOTE   %12.6f s  stamp %d  read %04X = %08X  expected %08X: the driver\'s next step carries the expected value, so this '
                'callback was not the read\'s (a lost callback line paired it with a later one): not a wrong read' % (
                    te, t['t_cb'] % WRAP_US, t['reg'], ev['value'], ev['expected']))
    elif k == 'unconfirmed':
        gap = rec.get('gap_ms')
        if gap is None:                   # no transfer of a channel change follows in what was looked at
            where = ('the rest of its channel change is missing from the capture (a burst of lost lines pairs the submit with a later '
                     'callback of the same URB address)')
        elif gap > 5:
            where = ('the rest of its channel change is missing from the capture: the next transfer of one follows %+.1f ms later (a burst of '
                      'lost lines pairs the submit with a later callback of the same URB address)' % gap)
        else:
            where = 'the rest of its channel change is in the capture (next transfer %+.1f ms later): look at this one by hand' % gap
        head = ('NOTE   %12.6f s  stamp %d  read %04X = %08X  expected %08X, took %d µs: the driver\'s next step does not confirm the value: '
                'not counted as a wrong read (%s)' % (te, t['t_cb'] % WRAP_US, t['reg'], ev['value'], ev['expected'], t['dur'], where))
    elif k == 'ro' and ev['value'] == HSSI_PARM1_INIT:
        head = 'NOTE   %12.6f s  stamp %d  read %04X = %08X  the init value again, after a read of %08X: not a wrong read' % (
            te, t['t_cb'] % WRAP_US, t['reg'], ev['value'], ev['expected'])
    else:
        head = 'EVENT %12.6f s  stamp %d  read %04X = %08X  0x%04X is written once, at init (%08X); previous read %08X' % (
            te, t['t_cb'] % WRAP_US, t['reg'], ev['value'], t['reg'], HSSI_PARM1_INIT, ev['expected'])
    since = rec['since_h2c']
    out = [head, '        config() read: %s; transfers of other contexts in the same config() call: %s; H2C code ended %s before; overlap: %s' % (
        'yes' if t['cfg'] else 'no', ', '.join('%s x%d' % kv for kv in sorted(rec['inside'].items())) or 'none',
        'never' if since is None else '%.0f µs' % (since / 1.0), 'yes' if t['overlap'] else 'no')]
    prev = None
    for u in rec['before'] + [t] + rec.get('after', []):
        out.append(line(u, t['t_cb']) + ('   <<<' if u is t else ''))
    return '\n'.join(out)


def summary(counts, hist, hist_bad, hours, gap_hist=None, gap_hist_bad=None):
    out = []
    out.append('  transactions %d: %s; overlapping control transfers %d (%d of them not part of config())' % (
        counts['txn'], ', '.join('%s %d' % (k, counts[k]) for k in ('config', 'h2c', 'logger', 'other', 'usb-core', 'error') if counts[k]),
        counts['overlap'], counts['overlap_foreign']))
    out.append('  config() calls %d: with other contexts\' transfers inside %d, with the H2C code inside %d%s' % (
        counts['windows'], counts['windows_foreign'], counts['windows_h2c'],
        ('; register state cleared %d times (block transfers)' % counts['state_cleared']) if counts['state_cleared'] else ''))
    kinds = ', '.join('%s %d' % (k[4:], counts[k]) for k in sorted(counts) if k.startswith('bad_channel_')
                      or (k.startswith('bad_') and k not in ('bad_rf', 'bad_mac', 'bad_ro', 'bad_channel', 'bad_cut',
                                                             'bad_in_config', 'bad_outside_config')))
    wrong = counts['bad_rf'] + counts['bad_mac'] + counts['bad_ro']
    out.append('  wrong reads: %d = RF 0x18 readback with bits other than the channel %d [%s], MAC register %d, '
               '0x0820 other than 0x%08X %d; %d in config(), %d elsewhere' % (
                   wrong, counts['bad_rf'], kinds or '-', counts['bad_mac'], HSSI_PARM1_INIT, counts['bad_ro'],
                   counts['bad_in_config'], counts['bad_outside_config']))
    out.append('  not wrong reads: %d RF readbacks with only the channel differing (lost capture lines); %d reads of 0x0824 after a cut HSPI sequence; '
               '%d transfers longer than %d ms (callback line lost: not judged)' % (
                   counts['bad_channel'], counts['bad_cut'], counts['suspect'], SUSPECT_US // 1000))
    if hours:
        out.append('  per hour: config() calls %.0f, H2C checks %.0f, wrong reads %.2f' % (
            counts['windows'] / hours, counts['h2c_check'] / hours, wrong / hours))
    if counts['lost_callback'] or counts['lost_submit']:
        out.append('  capture lines lost: %d callbacks, %d submits (usbmon drops events when the reader falls behind)' % (
            counts['lost_callback'], counts['lost_submit']))
    if counts['bad_unconfirmed'] or counts['bad_unused']:
        out.append('  differing reads of the driver in config() not counted, because its next step does not confirm them: %d (next step '
                   'missing or silent: lost lines?; of these %d with the rest of the channel change missing from the capture), %d (next step '
                   'carries the expected value: lost callback line)' % (
                       counts['bad_unconfirmed'], counts['unconfirmed_gap'], counts['bad_unused']))
    out.append('  config() reads of the watched registers by µs since the H2C code last ended (all / differing):')
    for b in list(H2C_BUCKETS_US) + ['none']:
        if hist[b]:
            out.append('     %-12s %7d / %d' % (('none' if b == 'none' else '< %d' % b), hist[b], hist_bad[b]))
    if gap_hist is not None:
        out.append('  the same reads by µs since the previous transfer of any context ended (all / differing):')
        for b in list(GAP_BUCKETS_US) + ['none']:
            if gap_hist[b]:
                out.append('     %-12s %7d / %d' % (('none' if b == 'none' else '< %d' % b), gap_hist[b], gap_hist_bad[b]))
    return '\n'.join(out)


def batch(files, context, limit, out, quiet=False, carry=False):
    """Analyse the files in order; returns the totals (a Counter)."""
    grand = collections.Counter()
    ghist, ghist_bad = collections.Counter(), collections.Counter()
    ggap, ggap_bad = collections.Counter(), collections.Counter()
    st = None
    for fn in files:
        addr = stick_address(fn)
        out.write('== %s\n' % fn)
        if addr is None:
            out.write('   no stick (no vendor control transfers found)\n')
            st = None
            continue
        if st is None or not carry:
            st = Stream(context=context)
        st.events = []
        shown = [0]

        def emit(rec, stream, shown=shown):
            stream.events.append(rec)
            k = rec['ev']['kind']
            if k == 'cut' or (k == 'rf' and rf_classes(rec['ev']) == ['channel']):
                return                            # counted in the summary; the context is not needed
            if shown[0] < limit:
                shown[0] += 1
                if not quiet:
                    out.write(event_text(rec, stream.t0) + '\n')

        st.emit = emit
        c0, h0, hb0 = collections.Counter(st.counts), collections.Counter(st.hist), collections.Counter(st.hist_bad)
        g0, gb0 = collections.Counter(st.gap_hist), collections.Counter(st.gap_hist_bad)
        parser = Parser(addr)
        first = last = None
        n = 0
        st.t0 = None
        with open_any(fn) as f:
            for ln in f:
                t = parser.feed(ln)
                if t is None:
                    continue
                if first is None:
                    first = t['t_cb']
                last = t['t_cb']
                st.push(t)
                n += 1
        st.counts['lost_submit'] += parser.lost['submit']
        st.flush()
        if not n:
            out.write('   no control transactions\n')
            continue
        hours = (last - first) / 3.6e9
        out.write('   %d control transactions in %.1f min\n' % (n, hours * 60))
        out.write(summary(st.counts - c0, st.hist - h0, st.hist_bad - hb0, hours, st.gap_hist - g0, st.gap_hist_bad - gb0) + '\n')
        grand.update(st.counts - c0)
        ghist.update(st.hist - h0)
        ghist_bad.update(st.hist_bad - hb0)
        ggap.update(st.gap_hist - g0)
        ggap_bad.update(st.gap_hist_bad - gb0)
    if len(files) > 1:
        out.write('== all %d files (%s)\n' % (len(files), 'state carried from file to file' if carry else 'each started with an empty register state'))
        out.write(summary(grand, ghist, ghist_bad, None, ggap, ggap_bad) + '\n')
    return grand


def follow(args):
    """The batch logic on the live capture: new lines are fed as they are written."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from modeaglog import Follower
    capture = args.capture or args.files[0]
    addr = stick_address(capture)
    if addr is None:
        sys.exit('error: no stick in %s' % capture)
    fol = Follower(capture)
    parser = Parser(addr)
    st = Stream(context=args.context)
    started = time.time()

    def stamp():
        return time.strftime('%Y-%m-%dT%H:%M:%S%z')

    with open(args.log, 'a', buffering=1) as logf:
        def log(text):
            logf.write(text + '\n')
            print(text)
            sys.stdout.flush()

        def emit(rec, stream):
            for i, ln in enumerate(event_text(rec, st.t0).splitlines()):
                log('%s %s' % (stamp() if i == 0 else '            ', ln))

        st.emit = emit
        log('%s readbacks start pid=%d capture=%s (log-only, never touches the stick)' % (
            stamp(), os.getpid(), capture))
        last_sum = started
        first = True
        try:
            while True:
                rotated = False
                for ln in fol.read('end' if first else None):
                    if ln is None:
                        rotated = True
                        continue
                    t = parser.feed(ln)
                    if t is not None:
                        st.push(t)
                st.counts['lost_submit'] += parser.lost['submit']
                parser.lost['submit'] = 0
                first = False
                if rotated:
                    st.flush()          # deliver events that waited for their context
                    log('%s capture rotated %d (register state kept)' % (stamp(), fol.rotations))
                now = time.time()
                if now - last_sum >= args.interval:
                    st._drain()
                    log('%s summary after %.2f h%s\n%s' % (stamp(), (now - started) / 3600.0,
                        ' (events still waiting for context: %d)' % len(st.pending) if st.pending else '',
                        '\n'.join('    ' + x for x in summary(st.counts, st.hist, st.hist_bad, (now - started) / 3600.0,
                                                               st.gap_hist, st.gap_hist_bad).splitlines())))
                    last_sum = now
                time.sleep(args.poll)
        except KeyboardInterrupt:
            st.flush()
            log('%s readbacks stopped' % stamp())
    return 0


def main():
    ap = argparse.ArgumentParser(description='find register reads that differ from what was last written (usbmon captures; see module docstring)')
    ap.add_argument('--context', type=int, default=8, help='transfers shown before and after each event (default 8)')
    ap.add_argument('--max', type=int, default=40, help='events shown per file (default 40)')
    ap.add_argument('--quiet', action='store_true', help='summaries only')
    ap.add_argument('--carry', action='store_true', help='carry the register state from one file to the next (contiguous files)')
    ap.add_argument('--follow', action='store_true', help='follow the live capture and log')
    ap.add_argument('--capture', help='capture file to follow (default: the first FILE)')
    ap.add_argument('--log', default='/var/log/wifi-calmond/readbacks.log')
    ap.add_argument('--poll', type=float, default=5.0)
    ap.add_argument('--interval', type=float, default=3600.0, help='seconds between summary lines')
    ap.add_argument('files', nargs='+')
    a = ap.parse_args()
    if a.follow:
        return follow(a)
    batch(a.files, a.context, a.max, sys.stdout, a.quiet, a.carry)
    return 0


if __name__ == '__main__':
    sys.exit(main())
