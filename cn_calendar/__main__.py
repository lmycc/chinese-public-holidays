# -*- coding: utf-8 -*-
"""命令行入口：python -m cn_calendar [日期]

不带参数输出今天的情况；带日期（可多个）输出每天的判断结果。
"""
from __future__ import absolute_import, print_function, unicode_literals

import datetime
import sys

from cn_calendar.utils import (
    get_holiday_detail,
    get_holiday_name,
    is_holiday,
    is_in_lieu,
    is_workday,
    parse_date,
)


def _describe(date):
    on_holiday, _name = get_holiday_detail(date)
    kind = "节假日" if on_holiday else "工作日"
    holiday = get_holiday_name(date)
    if holiday:
        kind = "{0}（{1}）".format(kind, holiday)
    if is_in_lieu(date):
        kind += " · 调休休息"
    return "{0}\t周{1}\t{2}\tworkday={3}".format(
        date.isoformat(), "一二三四五六日"[date.weekday()], kind, is_workday(date)
    )


def _print(line):
    """Write a unicode line on both interpreters without ASCII errors."""
    out = sys.stdout
    if hasattr(out, "buffer"):  # Python 3
        out.write(line + "\n")
    else:  # Python 2
        out.write(line.encode("utf-8") + b"\n")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv:
        try:
            dates = [parse_date(item) for item in argv]
        except (TypeError, ValueError) as exc:
            sys.stderr.write("bad date: {0}\n".format(exc))
            return 2
    else:
        dates = [datetime.date.today()]
    for date in dates:
        _print(_describe(date))
    return 0


if __name__ == "__main__":
    sys.exit(main())
