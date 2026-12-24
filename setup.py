# -*- coding: utf-8 -*-
"""Packaging for cn_calendar. Written to build on both Python 2.7 and 3.x."""
from __future__ import absolute_import, unicode_literals

import io
import os
import re

try:
    from setuptools import setup
except ImportError:  # pragma: no cover - very old interpreters
    from distutils.core import setup

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = "cn_calendar"


def read(*parts):
    with io.open(os.path.join(HERE, *parts), encoding="utf-8") as handle:
        return handle.read()


def find_version():
    match = re.search(
        r"^__version__ = ['\"]([^'\"]+)['\"]",
        read(PACKAGE, "__init__.py"),
        re.M,
    )
    if not match:
        raise RuntimeError("cannot locate __version__")
    return match.group(1)


setup(
    name="chinese-public-holidays",
    version=find_version(),
    description="中国法定节假日 / 工作日判断，兼容 Python 2.7 与全部 Python 3 版本",
    long_description=read("README.md"),
    long_description_content_type="text/markdown",
    packages=[PACKAGE],
    license="MIT",
    author="Kbot",
    url="https://github.com/lmycc/chinese-public-holidays",
    project_urls={
        "Source": "https://github.com/lmycc/chinese-public-holidays",
        "Changelog": "https://github.com/lmycc/chinese-public-holidays/blob/main/CHANGELOG.md",
    },
    keywords=["china", "holiday", "workday", "calendar", "节假日", "工作日", "调休"],
    # No install_requires on purpose: the package runs on the standard library alone.
    python_requires=">=2.7, !=3.0.*, !=3.1.*, !=3.2.*",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 2",
        "Programming Language :: Python :: 2.7",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.3",
        "Programming Language :: Python :: 3.4",
        "Programming Language :: Python :: 3.5",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: Implementation :: CPython",
        "Programming Language :: Python :: Implementation :: PyPy",
        "Topic :: Office/Business :: Scheduling",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
)
