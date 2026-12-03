#!/usr/bin/env python3
"""Extract exported-symbol CRCs straight from a MODVERSIONS vmlinux ELF.

Reads __ksymtab/__ksymtab_gpl + __kcrctab/__kcrctab_gpl (PREL32 kernel_symbol)
and prints Module.symvers-style lines: "0xCRC<TAB>symbol<TAB>vmlinux<TAB>EXPORT_SYMBOL"
"""
import struct
import sys


def main():
    data = open(sys.argv[1], "rb").read()
    assert data[:4] == b"\x7fELF" and data[4] == 2, "need ELF64"
    e_shoff = struct.unpack_from("<Q", data, 0x28)[0]
    e_shentsize = struct.unpack_from("<H", data, 0x3A)[0]
    e_shnum = struct.unpack_from("<H", data, 0x3C)[0]
    e_shstrndx = struct.unpack_from("<H", data, 0x3E)[0]
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        name, typ, flags, addr, offset, size = struct.unpack_from("<IIQQQQ", data, off)
        secs.append({"name": name, "addr": addr, "off": offset, "size": size})
    st = secs[e_shstrndx]["off"]

    def sname(n):
        end = data.index(b"\x00", st + n)
        return data[st + n:end].decode(errors="ignore")

    byname = {}
    for s in secs:
        s["sname"] = sname(s["name"])
        byname[s["sname"]] = s

    if "__ksymtab_strings" not in byname:
        print("no __ksymtab_strings", file=sys.stderr)
        return 1
    strs = data[byname["__ksymtab_strings"]["off"]:][: byname["__ksymtab_strings"]["size"]]
    strbase = byname["__ksymtab_strings"]["addr"]

    def get(name):
        s = byname[name]
        return s["addr"], data[s["off"]:s["off"] + s["size"]]

    total = 0
    for tab, crc in (("__ksymtab", "__kcrctab"), ("__ksymtab_gpl", "__kcrctab_gpl")):
        if tab not in byname or crc not in byname:
            continue
        taddr, t = get(tab)
        _, c = get(crc)
        n = len(t) // 12
        for i in range(n):
            vo, no, nso = struct.unpack_from("<iii", t, i * 12)
            name_addr = taddr + i * 12 + 4 + no
            idx = name_addr - strbase
            if idx < 0 or idx >= len(strs):
                continue
            end = strs.find(b"\x00", idx)
            nm = strs[idx:end].decode(errors="ignore")
            if not nm:
                continue
            if (i + 1) * 4 > len(c):
                continue
            crcval = struct.unpack_from("<I", c, i * 4)[0]
            export = "EXPORT_SYMBOL_GPL" if tab == "__ksymtab_gpl" else "EXPORT_SYMBOL"
            print(f"0x{crcval:08x}\t{nm}\tvmlinux\t{export}\t")
            total += 1
    print(f"# extracted {total} symbols", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
