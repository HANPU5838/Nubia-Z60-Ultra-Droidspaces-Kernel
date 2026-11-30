#!/usr/bin/env python3
"""Compare a kernel's Module.symvers against the CRCs the Evolution X (cerro/A17)
vendor modules expect. Zero mismatches == the modules will load."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED = json.load(open(os.path.join(HERE, "evo_expected_crc.json")))

def load_symvers(path):
    d = {}
    for line in open(path, "r", errors="ignore"):
        parts = line.split()
        if len(parts) >= 4 and parts[0].startswith("0x"):
            d[parts[1]] = int(parts[0], 16)
    return d

def main():
    kern = load_symvers(sys.argv[1])
    bad, ok, missing = [], 0, 0
    for sym, crcs in EXPECTED.items():
        exp = crcs[0]
        if sym not in kern:
            missing += 1
            continue
        if kern[sym] == exp:
            ok += 1
        else:
            bad.append((sym, exp, kern[sym]))
    print(f"vendor symbols: {len(EXPECTED)}  matched: {ok}  missing: {missing}  CRC mismatch: {len(bad)}")
    for s, e, a in bad[:40]:
        print(f"  MISMATCH {s}: expected {hex(e)} got {hex(a)}")
    if bad:
        print("EVO CRC CHECK: FAIL")
        return 1
    print("EVO CRC CHECK: PASS")
    return 0

if __name__ == "__main__":
    sys.exit(main())
