#!/usr/bin/env python3
"""readprobe.py - does a register read come back wrong when another read precedes it closely?

Why: in six healthy sessions the rtl8xxxu driver's read of a baseband register came back
wrong inside a channel change, and in five of them the read followed within 0.35 ms after
the 1-byte read of REG_HMTFR (0x01CC) that the driver's rate-adaptation work item makes in
another thread (agent/JOURNAL.md, Dec 1, daily run). This tool repeats such pairs from user
space, with its own transfer buffers, to see whether wrong data can be had without the
driver's threads. One pair is
  - the predecessor read: 1 byte of 0x01CC, or a control (another 1-byte read, a 4-byte
    read, nothing);
  - a pause (see --delays): the victim is submitted when the blocking wait for the
    predecessor returns, or right behind it, or a fixed number of microseconds after its
    submission;
  - the victim read: 4 bytes of a register whose value is known, through the predecessor's
    data buffer when that is through, as the driver uses one buffer for every register
    transfer (--separate-buffers gives it its own).
The pause that the stick sees is the one in the capture (the victim's submit stamp minus
the predecessor's callback stamp); scripts/probetiming.py in the capture directory lists it.

It never writes a register: every transfer is a control-IN (bmRequestType 0xC0, bRequest
0x05, REALTEK_USB_READ in rtl8xxxu_core.c) through usbfs (USBDEVFS_SUBMITURB and
USBDEVFS_REAPURB, include/uapi/linux/usbdevice_fs.h; a control URB's buffer is the 8-byte
setup packet followed by the data area).

It must not put its predecessor read right before one of the driver's own reads inside a
channel change, where a wrong read is written back. So it makes pairs only in the quiet
stretch that follows a scan: it reads the usbmon capture itself (no second thread, so
that nothing competes for the processor), pairs start --settle seconds after the last
write of a scan and stop --window seconds after that scan began or at the next such write
(scans come every 300 s, two 5.3 s apart, so the stretch lasts about 290 s). It stops when
wlan0 is no longer associated.

Usage: sudo nice -n -20 python3 -I readprobe.py --helper /home/florian/wedge-tools/readprobe
           [--pairs 1000] [--window 100] [--log FILE]   (see --help)

With --helper the pairs are made by the compiled tools/readprobe.c, which times them in
microseconds (a Python process on a Raspberry Pi 1 needs about 1.5 ms between two submits,
more than the driver's 0.1-0.35 ms); this script then only waits for the quiet stretch,
reads the baseline and collects the counts. Without --helper the pairs are made here, in
the same file's Dev class, with that coarse timing. niceness -20 gives the probe the
processor as soon as a wait ends.
"""
import argparse
import collections
import ctypes
import errno
import glob
import os
import signal
import struct
import subprocess
import sys
import time

VENDOR_READ = 0xC0
REALTEK_USB_CMD_REQ = 0x05
URB_TYPE_CONTROL = 2
HMTFR = 0x01CC
PTR = ctypes.sizeof(ctypes.c_void_p)
VICTIM_LEN = 4

# Predecessor reads: (register, length) or None.
PREDECESSORS = collections.OrderedDict([
    ('hmtfr1', (HMTFR, 1)),       # what the driver's work item reads (rtl8xxxu_gen1_h2c_cmd)
    ('r0522_1', (0x0522, 1)),     # another 1-byte read (the register watcher's)
    ('r0900_4', (0x0900, 4)),     # a 4-byte read of a register that reads 0
    ('none', None),
])
SCAN_FIRST_REG = 0x0550           # REG_BEACON_CTRL (rtl8xxxu_regs.h:680): the first transfer of every scan is a read of it
# Substrings of capture lines: control-out submits of registers rtl8xxxu_config() writes.
SCAN_SIGNS = tuple(' 40 05 %04x ' % r for r in
                   (0x0550, 0x0608, 0x0E08, 0x086C, 0x0838, 0x0603, 0x0800, 0x0900, 0x0884, 0x0824, 0x0840))
REAP_ERRORS = (errno.EPIPE, errno.EPROTO, errno.EOVERFLOW, errno.ETIME, errno.EIO, errno.ENOENT, errno.ENXIO)
WAIT = 'w'                        # --delays entry: the victim is submitted when the wait for the predecessor returns
QUEUED = 'q'                      # --delays entry: the victim is submitted without waiting
WAIT_ALARM_S = 5                  # a blocking wait longer than this kills the probe (SIGALRM)


class Urb(ctypes.Structure):
    """struct usbdevfs_urb without the iso packet descriptors (natural alignment); used for its layout."""
    _fields_ = [('type', ctypes.c_uint8), ('endpoint', ctypes.c_uint8), ('status', ctypes.c_int32),
                ('flags', ctypes.c_uint32), ('buffer', ctypes.c_void_p), ('buffer_length', ctypes.c_int32),
                ('actual_length', ctypes.c_int32), ('start_frame', ctypes.c_int32),
                ('number_of_packets', ctypes.c_int32), ('error_count', ctypes.c_int32),
                ('signr', ctypes.c_uint32), ('usercontext', ctypes.c_void_p)]


def ioctl_codes(size=None, ptr=None):
    """(SUBMITURB, REAPURB, REAPURBNDELAY, DISCARDURB) for a struct size and a pointer size.

    _IOR('U', 10, struct usbdevfs_urb), _IOW('U', 12, void *), _IOW('U', 13, void *), _IO('U', 11):
    dir << 30 | size << 16 | 'U' << 8 | nr, with _IOR = 2, _IOW = 1, _IO = 0.
    """
    size = ctypes.sizeof(Urb) if size is None else size
    ptr = PTR if ptr is None else ptr
    base = 0x55 << 8
    return ((2 << 30) | (size << 16) | base | 10, (1 << 30) | (ptr << 16) | base | 12,
            (1 << 30) | (ptr << 16) | base | 13, base | 11)


_LIBC = None


def libc():
    """libc's ioctl(int, unsigned long, void *), with errno. fcntl.ioctl() is not used: it gives the
    kernel a copy of the argument, which an asynchronous URB does not survive."""
    global _LIBC
    if _LIBC is None:
        _LIBC = ctypes.CDLL(None, use_errno=True)
        _LIBC.ioctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_void_p]
        _LIBC.ioctl.restype = ctypes.c_int
    return _LIBC


class Req:
    """One control-IN request that can be submitted again: the URB, the data buffer (setup packet,
    then the data area), and what was asked."""
    __slots__ = ('key', 'addr', 'reg', 'length', 'urb', 'buf', 'err', 'val')

    def __init__(self, key):
        self.key, self.reg, self.length, self.err, self.val = key, None, 0, None, None
        self.buf = ctypes.create_string_buffer(8 + 4)
        self.urb = ctypes.create_string_buffer(ctypes.sizeof(Urb))
        self.addr = ctypes.addressof(self.urb)
        self.urb[Urb.type.offset] = URB_TYPE_CONTROL
        self._put(Urb.flags, 0)
        self._put(Urb.buffer_length, 12)
        self._put(Urb.signr, 0)
        self._put(Urb.usercontext, key)

    def setup(self, reg, length, buf=None):
        """Ask for `length` bytes of `reg`, into buf (default: this request's own buffer)."""
        self.reg, self.length, self.err, self.val = reg, length, None, None
        self.buf = self.buf if buf is None else buf
        struct.pack_into('<BBHHH', self.buf, 0, VENDOR_READ, REALTEK_USB_CMD_REQ, reg, 0, length)
        self._put(Urb.buffer, ctypes.addressof(self.buf))
        self._put(Urb.buffer_length, 8 + length)
        self._put(Urb.status, 0)
        self._put(Urb.actual_length, 0)
        return self

    def _put(self, field, val):
        """A URB field: pointers in the native size, the rest as 4 bytes ('P' needs the native format)."""
        struct.pack_into('P' if field.size == PTR else 'I', self.urb, field.offset, val)

    def _get(self, field):
        return struct.unpack_from('i', self.urb, field.offset)[0]

    @property
    def status(self):
        return self._get(Urb.status)

    @property
    def actual_length(self):
        return self._get(Urb.actual_length)

    def complete(self, data, status=0):
        """Offline use: store a completion as the kernel would."""
        struct.pack_into('i', self.urb, Urb.status.offset, status)
        struct.pack_into('i', self.urb, Urb.actual_length.offset, len(data) if status == 0 else 0)
        if status == 0:
            self.buf[8:8 + self.length] = bytes(data).ljust(self.length, b'\0')

    def value(self):
        """The bytes read, or None if the transfer did not complete with the wanted length."""
        if self.err or self.status or self.actual_length != self.length:
            return None
        return self.buf.raw[8:8 + self.length]


class Dev:
    """The stick through usbfs, with one request object per role (their addresses stay the same)."""

    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR)
        self.submit_code, self.reap_code, self.reap_nd_code, self.discard_code = ioctl_codes()
        self.pending = {}
        self.by_addr = {}
        self.ioctl = libc().ioctl
        self.reap_arg = ctypes.create_string_buffer(PTR)
        self.ra = Req(0x5A000001)            # the predecessor
        self.rb = Req(0x5A000002)            # the victim, own buffer
        self.rs = Req(0x5A000003)            # the victim, the predecessor's buffer

    def close(self):
        for r in list(self.pending.values()):
            if self.ioctl(self.fd, self.discard_code, ctypes.byref(r.urb)) < 0:
                break
            deadline = time.monotonic() + 1.0
            while r.key in self.pending and time.monotonic() < deadline:
                try:
                    self.poll()
                except (OSError, RuntimeError):
                    break
        os.close(self.fd)

    def submit(self, r):
        if self.ioctl(self.fd, self.submit_code, ctypes.byref(r.urb)) < 0:
            raise OSError(ctypes.get_errno(), 'submit of a read of 0x%04X failed: %s' % (r.reg, os.strerror(ctypes.get_errno())))
        self.pending[r.key] = r
        self.by_addr[r.addr] = r
        return r

    def _reap(self, code):
        ctypes.set_errno(0)
        if self.ioctl(self.fd, code, self.reap_arg) < 0:
            err = ctypes.get_errno()
            if err in (errno.EAGAIN, errno.EINTR):
                return None
            if err not in REAP_ERRORS:
                raise OSError(err, os.strerror(err))
        k = int.from_bytes(self.reap_arg.raw, sys.byteorder)
        r = self.pending.pop(k, None)
        if r is None:
            r = self.by_addr.pop(k, None)
            if r is not None:
                del self.pending[r.key]
        if r is None:
            raise RuntimeError('reaped a transfer that was not submitted (identifier 0x%X)' % k)
        self.by_addr.pop(r.addr, None)
        return r

    def poll(self):
        """A finished request or None; does not block. USBDEVFS_REAPURBNDELAY hands back the
        usercontext value of the finished URB; if that is not known here, its address is tried."""
        return self._reap(self.reap_nd_code)

    def wait(self, r, timeout_s=3.0):
        """Blocks (USBDEVFS_REAPURB) until r is reaped; r.val holds what it read."""
        deadline = time.monotonic() + timeout_s
        while r.key in self.pending:
            x = self._reap(self.reap_code)
            if x is r:
                break
            if x is None:
                if time.monotonic() > deadline:
                    raise OSError(errno.ETIME, 'no completion for a read of 0x%04X' % r.reg)
                continue
            if x.val is None:
                x.val = x.value()
        if r.val is None:
            r.val = r.value()
        return r

    def read(self, reg, length):
        self.submit(self.ra.setup(reg, length))
        self.wait(self.ra)
        v = self.ra.val
        self.ra.val = None
        return v


def pair(dev, pred, victim, delay, same_buffer):
    """One pair; `delay` is WAIT, QUEUED or a number of microseconds. Returns (predecessor or
    None, victim, queued): queued = the victim was submitted while the predecessor was still in
    flight.

  WAIT    the victim is submitted the moment the blocking wait for the predecessor returns
          (0.5-1.5 ms after its completion in practice on a Raspberry Pi 1: slower than the
          driver's thread, which needs 0.1-0.35 ms)
  QUEUED  right after the predecessor, without waiting
  N µs    N microseconds after the predecessor was submitted; if it is through by then (a
          non-blocking reap), the victim takes its buffer unless same_buffer is False
    """
    a = dev.submit(dev.ra.setup(*pred)) if pred else None
    through = False
    if a is not None:
        if delay == WAIT:
            dev.wait(a)
            through = True
        elif delay == QUEUED:
            through = False
        else:
            spin(delay)
            through = dev.poll() is a
    shared = through and same_buffer
    b = dev.rs if shared else dev.rb
    dev.submit(b.setup(victim, VICTIM_LEN, buf=a.buf if shared else None))
    if a is not None:
        dev.wait(a)
    dev.wait(b)
    return a, b, a is not None and not through


class CaptureTail:
    """Reads the usbmon capture as it grows (no thread): when did the last scan start, when was
    the last write of rtl8xxxu_config()?"""

    def __init__(self, capture='/var/log/usbmon-wifi.log'):
        self.capture = capture
        self.scan_start = None           # monotonic time of the last scan start
        self.last = None                 # monotonic time of the last config() write seen
        self.n_starts = 0
        self.fd = None
        self.rest = b''

    def _open(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
        self.fd = os.open(self.capture, os.O_RDONLY | os.O_NONBLOCK)
        os.lseek(self.fd, 0, os.SEEK_END)      # only what is written from now on
        self.rest = b''

    def check(self):
        """New lines of the capture since the last call (nothing if the capture is missing)."""
        if self.fd is None:
            try:
                self._open()
            except OSError:
                return                                        # no capture: nothing can be learned from it
        try:
            size = os.fstat(self.fd).st_size
        except OSError:
            self._open()
            return
        if size < os.lseek(self.fd, 0, os.SEEK_CUR):
            os.lseek(self.fd, 0, os.SEEK_SET)  # rotated with copytruncate: read the new file from its start
        chunks = []
        while True:
            try:
                d = os.read(self.fd, 1 << 16)
            except BlockingIOError:
                break
            if not d:
                break
            chunks.append(d)
            if len(d) < (1 << 16):
                break
        if not chunks:
            return
        data = self.rest + b''.join(chunks)
        cut = data.rfind(b'\n')
        self.rest = data[cut + 1:]
        self.feed(data[:cut + 1].decode('ascii', 'replace').splitlines())

    def feed(self, lines):
        for ln in lines:
            if ln is None:
                continue
            if 'S Ci:' in ln and ' c0 05 %04x ' % SCAN_FIRST_REG in ln:
                self.scan_start = time.monotonic()
                self.n_starts += 1
            elif 'S Co:' in ln and any(s in ln for s in SCAN_SIGNS):
                self.last = time.monotonic()

    def window_open(self, settle_s, window_s, now=None):
        """The quiet stretch after a scan: at least 6 s since the last scan began (a second scan
        follows the first after 5.3 s), at most window_s seconds after it began, and settle_s
        seconds without a config() write."""
        now = now or time.monotonic()
        if self.scan_start is None or self.last is None:
            return False
        return ((now - self.scan_start) >= 6.0 and (now - self.scan_start) <= window_s
                and (now - self.last) >= settle_s)

    def busy(self, now=None):
        """A config() write within the last 20 ms: a channel change may be going on."""
        return self.last is not None and (now or time.monotonic()) - self.last < 0.02


def spin(micros):
    if micros > 0:
        end = time.monotonic() + micros * 1e-6
        while time.monotonic() < end:
            pass


def linked():
    try:
        out = subprocess.run(['/usr/sbin/iw', 'dev', 'wlan0', 'link'], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return '?'
    return out.splitlines()[0] if out else '?'


def find_stick():
    for p in sorted(glob.glob('/sys/bus/usb/devices/*/idVendor')):
        d = os.path.dirname(p)
        try:
            if open(p).read().strip() != '7392':
                continue
            bus, dev = open(d + '/busnum').read().strip(), open(d + '/devnum').read().strip()
            return '/dev/bus/usb/%03d/%03d' % (int(bus), int(dev))
        except (OSError, ValueError):
            continue
    return None


def baseline(dev, regs):
    """Three plain reads of each register must agree; returns {register: value}."""
    out = {}
    for reg in regs:
        vals = []
        for _ in range(3):
            v = dev.read(reg, 4)
            vals.append(None if v is None else struct.unpack('<I', v)[0])
            time.sleep(0.05)
        if len(set(vals)) != 1 or vals[0] is None:
            sys.exit('error: register 0x%04X does not read steadily: %s' % (reg, vals))
        out[reg] = vals[0]
    return out


def run_variant(dev, gate, pred, victim, expect, delay, same_buffer, pairs, seconds, settle_s, window_s, log):
    """Pairs while the window is open, until `pairs` complete or `seconds` pass.

    Returns (done, wrong values, queued count, aborted pairs, window still open)."""
    wrong, aborted, done, queued = [], 0, 0, 0
    t_end = time.monotonic() + seconds
    try:
        while done < pairs and time.monotonic() < t_end:
            gate.check()
            if gate.busy() or not gate.window_open(settle_s, window_s):
                break                        # a channel change is going on, or the stretch is over
            signal.alarm(WAIT_ALARM_S)       # a blocking wait that never returns ends the probe
            try:
                a, b, was_queued = pair(dev, pred, victim, delay, same_buffer)
            except (OSError, RuntimeError) as e:
                aborted += 1
                log('error %s' % e)
                break
            gate.check()
            if gate.busy():
                aborted += 1                 # a channel change began while the pair was in flight
                break
            done += 1
            queued += was_queued
            v = b.val
            if v is None:
                wrong.append('status %d length %d' % (b.status, b.actual_length))
                log('bad   pred=%s delay=%s victim=0x%04X %s' % (pred, delay, victim, wrong[-1]))
                continue
            got = struct.unpack('<I', v)[0]
            if got != expect:
                wrong.append('0x%08X' % got)
                log('wrong pred=%s delay=%s queued=%s victim=0x%04X got 0x%08X expected 0x%08X' % (
                    pred, delay, was_queued, victim, got, expect))
    finally:
        signal.alarm(0)
    return done, wrong, queued, aborted, gate.window_open(settle_s, window_s)


def run_variant_helper(helper, path, capture, gate, pred, victim, expect, delay, same_buffer, pairs, seconds,
                       settle_s, window_s, burst, log):
    """run_variant() with the pairs made by the compiled helper (tools/readprobe.c), which times
    them in microseconds and stops by itself at the first config() write it sees in the capture.

    Returns (done, wrong values (placeholders, the log has them), queued count, aborted pairs,
    window still open)."""
    done, wrong, queued, aborted = 0, 0, 0, 0
    t_end = time.monotonic() + seconds
    mode = delay if isinstance(delay, str) else 't%d' % delay
    while done < pairs and time.monotonic() < t_end:
        gate.check()
        if gate.busy() or not gate.window_open(settle_s, window_s):
            break
        cmd = [helper, '--device', path, '--capture', capture, '--victim', '%04x' % victim,
               '--expect', '0x%x' % expect, '--mode', mode, '--pairs', str(min(burst, pairs - done)),
               '--max-ms', str(int(burst * 2)), '--pred', 'none' if not pred else '%04x:%d' % pred]
        if not same_buffer:
            cmd.append('--separate-buffers')
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.SubprocessError) as e:
            log('error helper: %s' % e)
            aborted += 1
            break
        summary = {}
        for ln in out.stdout.splitlines():
            if ln.startswith('readprobe '):
                for item in ln.split()[1:]:
                    k, _, v = item.partition('=')
                    summary[k] = v
            elif ln.startswith(('wrong', 'bad')):
                log('helper ' + ln)
        if out.stderr.strip():
            log('helper stderr: ' + out.stderr.strip()[:200])
        if 'pairs' not in summary:
            log('error helper: no summary line (rc %d)' % out.returncode)
            aborted += 1
            break
        done += int(summary['pairs'])
        wrong += int(summary['wrong'])
        queued += int(summary['queued'])
        aborted += int(summary['aborted'])
        if out.returncode != 0:
            log('helper rc=%d' % out.returncode)
            break
    return done, ['0x???????? (see log)'] * wrong, queued, aborted, gate.window_open(settle_s, window_s)


def main():
    ap = argparse.ArgumentParser(description='pairs of register reads with a pause between them; reads only (see module docstring)')
    ap.add_argument('--pairs', type=int, default=2000, help='pairs per variant (default 2000)')
    ap.add_argument('--seconds', type=float, default=20.0, help='time limit per variant (default 20)')
    ap.add_argument('--variants', default=','.join(PREDECESSORS), help='comma list of %s' % ', '.join(PREDECESSORS))
    ap.add_argument('--victims', default='0884,0820', help='comma list of registers read as the second transfer')
    ap.add_argument('--delays', default='w,q,150,250,350,450,600',
                    help='per variant: w = victim submitted when the wait for the predecessor returns; q = right after it; '
                         'a number = that many µs after its submission (default w,q,150,250,350,450,600)')
    ap.add_argument('--wait-pairs', type=int, default=400,
                    help='pairs for each w variant, which are slow (default 400)')
    ap.add_argument('--separate-buffers', action='store_true',
                    help='give the victim its own data buffer also when the predecessor is through (default: reuse it, as the driver does)')
    ap.add_argument('--wait-minutes', type=float, default=12.0, help='give up if no window opens within this time')
    ap.add_argument('--window', type=float, default=100.0,
                    help='pairs are made from the settle time until this many seconds after the scan began (default 100)')
    ap.add_argument('--settle', type=float, default=3.0, help='seconds without a config() write before pairs are made (default 3)')
    ap.add_argument('--capture', default='/var/log/usbmon-wifi.log')
    ap.add_argument('--log', help='append the run lines and every wrong read here')
    ap.add_argument('--helper', help='the compiled tools/readprobe.c: the pairs are made by it, in microseconds')
    ap.add_argument('--burst', type=int, default=300, help='pairs per helper call (default 300)')
    a = ap.parse_args()

    path = find_stick()
    if not path:
        sys.exit('error: no Realtek USB device (idVendor 7392) found')
    lines = []

    def log(text):
        lines.append('%s %s' % (time.strftime('%Y-%m-%dT%H:%M:%S'), text))

    log('readprobe start pid=%d device=%s link="%s" nice=%d (reads only)' % (os.getpid(), path, linked(), os.nice(0)))
    gate = CaptureTail(a.capture)
    dev = None
    rc = 1
    try:
        t_wait = time.monotonic() + a.wait_minutes * 60
        while True:
            gate.check()
            if gate.window_open(a.settle, a.window):
                break
            if time.monotonic() > t_wait:
                log('stop: no quiet stretch after a scan within %.0f minutes (%d scan starts seen)' % (a.wait_minutes, gate.n_starts))
                print('stop: no quiet stretch after a scan within %.0f minutes' % a.wait_minutes, flush=True)
                return 1
            time.sleep(0.2)
        log('window: quiet stretch after a scan (%d scan starts seen)' % gate.n_starts)
        dev = Dev(path)
        victims = [int(v, 16) for v in a.victims.split(',')]
        base = baseline(dev, victims)
        log('expected values: %s' % ', '.join('0x%04X=0x%08X' % kv for kv in base.items()))
        print('expected: %s' % ', '.join('0x%04X=0x%08X' % kv for kv in base.items()), flush=True)
        rc = 0
        for name in a.variants.split(','):
            pred = PREDECESSORS[name]
            for delay in a.delays.split(','):
                d = delay if delay in (WAIT, QUEUED) else int(delay)
                for victim in victims:
                    if not linked().startswith('Connected'):
                        log('stop: link is "%s"' % linked())
                        print('stop: link is "%s"' % linked(), flush=True)
                        return 1
                    t0 = time.monotonic()
                    run = run_variant if not a.helper else (
                        lambda dv, g, p_, v_, e_, d_, sb_, n_, s_, se_, w_, lg_: run_variant_helper(
                            a.helper, path, a.capture, g, p_, v_, e_, d_, sb_, n_, s_, se_, w_, a.burst, lg_))
                    done, wrong, queued, aborted, open_ = run(
                        dev, gate, pred, victim, base[victim], d, not a.separate_buffers,
                        (a.wait_pairs if d == WAIT else a.pairs) if not a.helper else a.pairs,
                        a.seconds, a.settle, a.window, log)
                    took = time.monotonic() - t0
                    log('run   pred=%-8s delay=%-5s victim=0x%04X pairs=%d queued=%d wrong=%d aborted=%d %.1fs' % (
                        name, delay, victim, done, queued, len(wrong), aborted, took))
                    print('pred=%-8s delay=%-5s victim=0x%04X  pairs=%6d queued=%6d  wrong=%3d  aborted=%d  %.1fs%s' % (
                        name, delay, victim, done, queued, len(wrong), aborted, took,
                        ('  e.g. ' + wrong[0]) if wrong else ''), flush=True)
                    if not open_:
                        log('stop: the quiet stretch is over')
                        print('stop: the quiet stretch is over', flush=True)
                        return rc
        log('readprobe end link="%s"' % linked())
        print('link: %s' % linked(), flush=True)
    finally:
        if dev is not None:
            dev.close()
        if a.log:
            with open(a.log, 'a') as f:
                f.write('\n'.join(lines) + '\n')
    return rc


if __name__ == '__main__':
    sys.exit(main())
