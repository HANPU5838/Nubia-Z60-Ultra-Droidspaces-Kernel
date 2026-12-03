#!/usr/bin/env python3
"""Parse kernel build errors, locate missing headers, patch Makefiles with -I."""
import os, re, sys

def find_header(root, name, cache):
    if name in cache: return cache[name]
    base = os.path.basename(name.strip('./'))
    for dp, dn, fn in os.walk(root):
        if '/.git' in dp: continue
        if base in fn:
            cache[name] = os.path.join(dp, base)
            return cache[name]
    cache[name] = None
    return None

def main():
    log, root = sys.argv[1], sys.argv[2]
    text = open(log, errors='ignore').read()
    cache = {}
    patched = 0
    # patterns: fatal error: './foo.h' file not found  /  'foo.h' file not found with <angled> include
    errs = re.findall(r"([^\s:]+\.(?:c|h)):(\d+):\d+: (?:fatal )?error: '([^']+)' file not found", text)
    for src, line, hdr in errs:
        srcpath = os.path.join(root, src) if not src.startswith('/') else src
        sdir = os.path.dirname(srcpath)
        if not os.path.isdir(sdir): continue
        hpath = find_header(root, hdr, cache)
        hdir = os.path.dirname(hpath) if hpath else sdir
        rel = os.path.relpath(hdir, root)
        mk = os.path.join(sdir, 'Makefile')
        if not os.path.exists(mk): continue
        content = open(mk).read()
        entry = f"ccflags-y += -I$(srctree)/{rel}" if rel != '.' else "ccflags-y += -I$(src)"
        if rel != '.' and entry in content: continue
        if rel == '.' and '-I$(src)' in content: continue
        with open(mk, 'a') as f:
            f.write(f"\n# auto-added for missing {hdr}\n{entry}\n")
        patched += 1
        print(f"patched {mk}: {entry}  (needed by {src}:{line})")
    print(f"TOTAL PATCHED: {patched}")
    return 0 if patched else 1

if __name__ == '__main__':
    sys.exit(main())
