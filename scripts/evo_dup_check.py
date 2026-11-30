#!/usr/bin/env python3
"""Reject kernels whose vmlinux exports collide with Evolution X vendor module exports."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = json.load(open(os.path.join(HERE, "evo_vendor_exports.json")))

def main():
    kern = {}
    for line in open(sys.argv[1], "r", errors="ignore"):
        parts = line.split()
        if len(parts) >= 4 and parts[2] == "vmlinux":
            kern[parts[1]] = parts[0]
    conflicts = sorted(s for s in VENDOR if s in kern)
    print(f"kernel vmlinux exports: {len(kern)}  vendor module exports: {len(VENDOR)}")
    print(f"duplicate-symbol conflicts: {len(conflicts)}")
    for s in conflicts[:40]:
        print(f"  CONFLICT {s} also exported by {VENDOR[s]}")
    if conflicts:
        print("EVO DUP CHECK: FAIL")
        return 1
    print("EVO DUP CHECK: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())
