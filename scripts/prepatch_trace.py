#!/usr/bin/env python3
"""Proactively add -I$(src) to every Makefile whose directory ships a trace header."""
import os, sys

SKIP = ('/include/trace/', '/tools/', '/scripts/', '/samples/', '/.git/')

def main():
    root = sys.argv[1]
    patched = 0
    dirs = set()
    for dp, dn, fn in os.walk(root):
        if any(s in dp + '/' for s in SKIP):
            continue
        for f in fn:
            if f.endswith('.h') and 'trace' in f.lower():
                dirs.add(dp)
    print(f"directories with trace headers: {len(dirs)}")
    for d in sorted(dirs):
        mk = os.path.join(d, 'Makefile')
        if not os.path.exists(mk):
            continue
        try:
            content = open(mk).read()
        except Exception:
            continue
        if '# auto: trace header include path' in content:
            continue
        with open(mk, 'a') as fh:
            fh.write("\n# auto: trace header include path\nccflags-y += -I$(src)\n")
        patched += 1
    print(f"PATCHED {patched} Makefiles")
    # explicit extras for angled includes
    extras = [
        ('drivers/vendor/common/nubia_hw_version', '-I$(src)'),
        ('drivers/soc/qcom', '-I$(srctree)/drivers/remoteproc'),
    ]
    for rel, flag in extras:
        mk = os.path.join(root, rel, 'Makefile')
        if not os.path.exists(mk):
            continue
        content = open(mk).read()
        if '# auto: explicit include' in content:
            continue
        with open(mk, 'a') as fh:
            fh.write(f"\n# auto: explicit include\nccflags-y += {flag}\n")
        patched += 1
        print(f"PATCHED extra {mk}: {flag}")
    print(f"TOTAL {patched}")
    return 0

if __name__ == '__main__':
    sys.exit(main())
