#!/usr/bin/env python3
"""One-off helper used in run 7 to add the English segment to every [[es‖ca]] marker.

  extract <file>            -> prints a JSON list of the file's 2-segment markers ({"i", "es"}), in order
  merge <file> <en.json>    -> en.json is a list of English strings, one per 2-segment marker, in the
                               same order; each [[es‖ca]] becomes [[es‖ca‖en]] in place.
3-segment markers are left alone, so the tool can be re-run on a partly translated file.
"""
import json, re, sys
from pathlib import Path

BI = re.compile(r"\[\[(.*?)\]\]", re.S)


def two_seg(m):
    return m.group(1).count("‖") == 1


def main():
    cmd, f = sys.argv[1], Path(sys.argv[2])
    t = f.read_text()
    ms = [m for m in BI.finditer(t) if two_seg(m)]
    if cmd == "extract":
        print(json.dumps([{"i": k, "es": m.group(1).split("‖")[0]} for k, m in enumerate(ms)], ensure_ascii=False, indent=0))
        return
    en = json.loads(Path(sys.argv[3]).read_text())
    if len(en) != len(ms):
        raise SystemExit(f"{f}: {len(ms)} markers but {len(en)} English strings")
    it = iter(en)
    out = BI.sub(lambda m: f"[[{m.group(1)}‖{next(it)}]]" if two_seg(m) else m.group(0), t)
    f.write_text(out)
    print(f"{f}: {len(ms)} markers translated")


main()
