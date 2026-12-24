# -*- coding: utf-8 -*-
"""Fetch the reference chinese_calendar sources into _tools/ref/ for data conversion."""
import os
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/liriansu-opus/chinese-calendar/master/chinese_calendar/"
FILES = ["__init__.py", "constants.py", "utils.py", "solar_terms.py"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ref")


def main():
    if not os.path.isdir(OUT):
        os.makedirs(OUT)
    bad = 0
    for name in FILES:
        dest = os.path.join(OUT, name)
        try:
            data = urllib.request.urlopen(BASE + name, timeout=40).read()
        except Exception as exc:  # noqa
            print("FAIL %s: %s" % (name, exc))
            bad += 1
            continue
        with open(dest, "wb") as handle:
            handle.write(data)
        print("OK %s %d bytes" % (name, len(data)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
