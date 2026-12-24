# -*- coding: utf-8 -*-
"""Parity test against the reference ``chinese_calendar`` package.

Skipped automatically unless the reference package is importable from
_tools/vendor (installed there by _tools/fetch_vendor.py). This is the strong
check that the rewritten, compact data behaves exactly like the original.
Run it on a Python that can import the reference package (3.10+):

    py -3.12 tests\\test_parity.py
"""
from __future__ import absolute_import, print_function, unicode_literals

import datetime
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "_tools", "vendor"))

try:
    import chinese_calendar as ref  # noqa: F401

    HAS_REF = True
except Exception:  # pragma: no cover - depends on environment
    HAS_REF = False

import cn_calendar as mine  # noqa: E402


@unittest.skipUnless(HAS_REF, "reference chinese_calendar not available")
class ParityTest(unittest.TestCase):
    def _dates(self):
        date = datetime.date(2004, 1, 1)
        while date <= datetime.date(2027, 12, 31):
            yield date
            date += datetime.timedelta(days=1)

    def test_is_workday_matches(self):
        bad = [d for d in self._dates() if ref.is_workday(d) != mine.is_workday(d)]
        self.assertEqual(bad, [], "%d mismatches, first: %s" % (len(bad), bad[:5]))

    def test_is_holiday_matches(self):
        bad = [d for d in self._dates() if ref.is_holiday(d) != mine.is_holiday(d)]
        self.assertEqual(bad, [])

    def test_is_in_lieu_matches(self):
        bad = [d for d in self._dates() if ref.is_in_lieu(d) != mine.is_in_lieu(d)]
        self.assertEqual(bad, [])

    def test_holiday_detail_matches(self):
        bad = []
        for d in self._dates():
            if ref.get_holiday_detail(d) != mine.get_holiday_detail(d):
                bad.append(d)
        self.assertEqual(bad, [])

    def test_holiday_detail_chinese_matches(self):
        bad = []
        for d in self._dates():
            if ref.get_holiday_detail(d, in_english=False) != mine.get_holiday_detail(d, in_english=False):
                bad.append(d)
        self.assertEqual(bad, [])

    def test_data_tables_match(self):
        self.assertEqual(set(ref.holidays.keys()), set(mine.holidays.keys()))
        self.assertEqual(set(ref.workdays.keys()), set(mine.workdays.keys()))
        self.assertEqual(set(ref.in_lieu_days.keys()), set(mine.in_lieu_days.keys()))
        for d, name in ref.holidays.items():
            self.assertEqual(mine.holidays[d], name, d)
        for d, name in ref.workdays.items():
            self.assertEqual(mine.workdays[d], name, d)

    def test_holiday_enum_values_match(self):
        for member in ref.Holiday:
            self.assertEqual(getattr(mine.Holiday, member.name).value, member.value)
            self.assertEqual(getattr(mine.Holiday, member.name).chinese, member.chinese)
            self.assertEqual(getattr(mine.Holiday, member.name).days, member.days)

    def test_get_holidays_matches(self):
        start, end = datetime.date(2018, 1, 1), datetime.date(2018, 12, 31)
        self.assertEqual(ref.get_holidays(start, end), mine.get_holidays(start, end))
        self.assertEqual(
            ref.get_holidays(start, end, include_weekends=False),
            mine.get_holidays(start, end, include_weekends=False),
        )

    def test_get_workdays_matches(self):
        start, end = datetime.date(2023, 1, 1), datetime.date(2023, 12, 31)
        self.assertEqual(ref.get_workdays(start, end), mine.get_workdays(start, end))
        self.assertEqual(
            ref.get_workdays(start, end, include_weekends=False),
            mine.get_workdays(start, end, include_weekends=False),
        )

    def test_find_workday_matches(self):
        base = datetime.date(2024, 2, 1)
        for delta in range(-10, 11):
            self.assertEqual(ref.find_workday(delta, base), mine.find_workday(delta, base), delta)

    def test_solar_terms_match_1900_2100(self):
        bad = []
        for year in range(1901, 2100):
            start = datetime.date(year, 1, 1)
            end = datetime.date(year, 12, 31)
            if ref.get_solar_terms(start, end) != mine.get_solar_terms(start, end):
                bad.append(year)
        self.assertEqual(bad, [], "years differing: {}".format(bad[:10]))


if __name__ == "__main__":
    if not HAS_REF:
        print("reference chinese_calendar not importable, skipping parity checks")
        sys.exit(0)
    unittest.main(verbosity=2)
