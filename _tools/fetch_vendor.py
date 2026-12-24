# -*- coding: utf-8 -*-
"""Install the reference chinesecalendar package into _tools/vendor for parity tests.

Keeps the comparison dependency inside the workspace instead of touching the
system interpreter. Run with a Python that can import it (3.10+):

    py -3.12 _tools\\fetch_vendor.py
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR = os.path.join(HERE, "vendor")


def main():
    if not os.path.isdir(VENDOR):
        os.makedirs(VENDOR)
    cmd = [
        sys.executable,
        "-m",
        "pip",
        "install",
        "chinesecalendar",
        "--target",
        VENDOR,
        "--no-deps",
        "--quiet",
    ]
    print(" ".join(cmd))
    return subprocess.call(cmd)


if __name__ == "__main__":
    sys.exit(main())
