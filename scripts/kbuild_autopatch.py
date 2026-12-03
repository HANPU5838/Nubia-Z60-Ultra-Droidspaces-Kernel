#!/usr/bin/env python3
"""Parse kernel build errors, locate the SOURCE file (from include chain), patch its Makefile with -I."""
import os, re, sys

RE_ERR = re.compile(r"(?P<file>[^\s:]+):(?P<line>\d+):\d+: (?:fatal )?error: '(?P<hdr>[^']+)' file not found")
RE_INC = re.compile(r"In file included from (?P<file>[^:]+):")

def main():
    log, root = sys.argv[1], sys.argv[2]
    lines = open(log, errors='ignore').read().splitlines()
    patched = 0
    seen = set()
    for i, ln in enumerate(lines):
        m = RE_ERR.search(ln)
        if not m:
            continue
        hdr = m.group('hdr')
        # walk backwards to collect include chain
        src = None
        j = i - 1
        while j >= 0 and not RE_ERR.search(lines[j]):
            mi = RE_INC.search(lines[j])
            if mi:
                src = mi.group('file').strip()
            if 'error:' in lines[j] or 'note:' in lines[j] or lines[j].startswith(' '):
                pass
            j -= 1
            if i - j > 40:
                break
        sdir = os.path.dirname(src) if src else None
        key = (sdir, hdr)
        if sdir in (None, '') or key in seen:
            continue
        seen.add(key)
        mk = os.path.join(root, sdir, 'Makefile')
        if not os.path.exists(mk):
            print(f"SKIP no Makefile for {sdir}")
            continue
        content = open(mk).read()
        # always add -I$(src) to the source dir
        if '-I$(src)' not in content:
            with open(mk, 'a') as f:
                f.write(f"\n# auto: source dir for include chain\nccflags-y += -I$(src)\n")
            patched += 1
            print(f"PATCHED {mk}: -I$(src)  (for {sdir} needing {hdr})")
    print(f"TOTAL PATCHED: {patched}")
    return 0 if patched else 1

if __name__ == '__main__':
    sys.exit(main())
