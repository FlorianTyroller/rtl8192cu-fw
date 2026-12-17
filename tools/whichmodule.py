#!/usr/bin/env python3
"""Which build of rtl8xxxu is in memory? (read-only; runs on the Pi as root)

The two builds carry the same srcversion, and /proc/modules gives whole pages, so neither
tells them apart. Their code differs in length (the control build's .text is 16 bytes
longer), so the addresses in the kernel's own symbol table (/proc/kallsyms), relative to
the module's core base (/proc/modules), can equal the symbol offsets of one file only.
/proc/kcore is not compiled into this kernel, so the bytes themselves cannot be read back.

usage (from homesever):
  ssh doorpi 'sudo -n python3 -I - FILE_A FILE_B [FILE_C ...]' < scripts/whichmodule.py
"""
import hashlib
import struct
import sys

SHF_ALLOC, SHF_EXECINSTR = 0x2, 0x4
SHT_SYMTAB, SHT_NOBITS = 2, 8


def sections(data):
    if data[:4] != b"\x7fELF" or data[4] != 1:
        raise SystemExit("not a 32-bit ELF file")
    end = "<" if data[5] == 1 else ">"
    e = struct.unpack_from(end + "HHIIIIIHHHHHH", data, 16)
    shoff, shentsize, shnum, shstrndx = e[5], e[10], e[11], e[12]

    def hdr(i):
        return struct.unpack_from(end + "10I", data, shoff + i * shentsize)

    strtab = hdr(shstrndx)[4]
    out = []
    for i in range(shnum):
        s = hdr(i)
        name = data[strtab + s[0]:data.index(b"\0", strtab + s[0])].decode()
        out.append(dict(index=i, name=name, type=s[1], flags=s[2], offset=s[4], size=s[5], link=s[6]))
    return out


def core_code(data):
    """The core executable sections (not .init/.exit) in index order, as dicts."""
    return [s for s in sections(data) if s["flags"] & SHF_ALLOC and s["flags"] & SHF_EXECINSTR
            and not s["name"].startswith(".init") and not s["name"].startswith(".exit")]


def symbols(data, shndx):
    """[(name, st_value)] of the named functions and objects in section shndx, by address."""
    secs = sections(data)
    out = []
    for s in secs:
        if s["type"] == SHT_SYMTAB:
            strtab = secs[s["link"]]["offset"]
            for i in range(s["size"] // 16):
                name, value, size, info, other, n = struct.unpack_from("<IIIBBH", data, s["offset"] + i * 16)
                if n == shndx and info & 0xF in (1, 2) and name:
                    nm = data[strtab + name:data.index(b"\0", strtab + name)].decode()
                    if not nm.startswith("$"):
                        out.append((nm, value))
    return sorted(set(out), key=lambda x: x[1])


def loaded_base():
    for line in open("/proc/modules"):
        p = line.split()
        if p[0] == "rtl8xxxu":
            return int([t for t in p if t.startswith("0x")][0], 16), int(p[1])
    raise SystemExit("rtl8xxxu not loaded")


def main():
    base, memsize = loaded_base()
    print("loaded: core base 0x%x, %d bytes in /proc/modules, srcversion %s" % (
        base, memsize, open("/sys/module/rtl8xxxu/srcversion").read().strip()))
    kallsyms = {}
    for line in open("/proc/kallsyms"):
        p = line.split()
        if len(p) >= 3 and p[2].startswith("rtl8xxxu") and int(p[0], 16):
            kallsyms[p[2]] = int(p[0], 16) - base
    print("kallsyms: %d module symbols with an address (relative to the core base)" % len(kallsyms))
    builds, texts = [], []
    for fn in sys.argv[1:]:
        data = open(fn, "rb").read()
        ex = core_code(data)
        text = ex[0]
        syms = symbols(data, text["index"])
        texts.append(syms)
        match = [(nm, v) for nm, v in syms if kallsyms.get(nm) == v]
        seen = [(nm, v) for nm, v in syms if nm in kallsyms]
        top = max([v for _, v in match] or [0])
        builds.append(dict(fn=fn, sha=hashlib.sha256(data).hexdigest(), n=len(seen), m=len(match)))
        print("file %s\n  sha256 %s\n  core code sections %s; the first (%s) has %d bytes and %d named symbols; "
              "%d of them are in kallsyms: %d of those at the file's offset (the highest at +0x%x)" % (
                  fn, builds[-1]["sha"], ", ".join(s["name"] for s in ex), text["name"], text["size"], len(syms),
                  len(seen), len(match), top))
    for i in range(1, len(builds)):
        a = dict(texts[0])
        b = dict(texts[i])
        common = [nm for nm in a if nm in b and a[nm] != b[nm]]
        if not common:
            print("files 1 and %d: the same symbol offsets" % (i + 1))
            continue
        low = min(min(a[nm], b[nm]) for nm in common)
        print("files 1 and %d: %d symbols lie at different offsets (from +0x%x on); at those the kernel's table agrees with file 1 at %d and with file %d at %d" % (
            i + 1, len(common), low,
            sum(1 for nm in common if kallsyms.get(nm) == a[nm]),
            i + 1, sum(1 for nm in common if kallsyms.get(nm) == b[nm])))
    best = [i + 1 for i, b in enumerate(builds) if b["n"] and b["m"] == b["n"]]
    print("all of a file's known symbols at the kernel's addresses: file(s) %s" % (best or "none"))


if __name__ == "__main__":
    main()
