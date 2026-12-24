# -*- coding: utf-8 -*-
"""Behaviour tests for cn_calendar. Written for Python 2.7 and every Python 3."""
from __future__ import absolute_import, unicode_literals

import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cn_calendar as cal  # noqa: E402
from cn_calendar.constants import max_date, min_date, supported_years  # noqa: E402


class HolidayApiTest(unittest.TestCase):
    def test_plain_weekend_is_holiday(self):
        self.assertTrue(cal.is_holiday(datetime.date(2024, 10, 5)))
        self.assertFalse(cal.is_workday(datetime.date(2024, 10, 5)))

    def test_plain_weekday_is_workday(self):
        self.assertTrue(cal.is_workday(datetime.date(2024, 10, 8)))
        self.assertFalse(cal.is_holiday(datetime.date(2024, 10, 8)))

    def test_national_day_2024(self):
        for day in range(1, 8):
            self.assertTrue(cal.is_holiday(datetime.date(2024, 10, day)))

    def test_make_up_workday_on_weekend(self):
        # 2024-09-29 (Sunday) is a make-up working day for National Day
        self.assertTrue(cal.is_workday(datetime.date(2024, 9, 29)))
        self.assertFalse(cal.is_holiday(datetime.date(2024, 9, 29)))
        self.assertFalse(cal.is_in_lieu(datetime.date(2024, 9, 29)))

    def test_is_in_lieu(self):
        self.assertFalse(cal.is_in_lieu(datetime.date(2006, 2, 1)))
        self.assertTrue(cal.is_in_lieu(datetime.date(2006, 2, 2)))

    def test_spring_festival_2020_extension(self):
        # 2020 Spring Festival was extended because of the epidemic
        self.assertTrue(cal.is_holiday(datetime.date(2020, 2, 2)))

    def test_accepts_datetime(self):
        self.assertTrue(cal.is_holiday(datetime.datetime(2024, 10, 1, 12, 30)))

    def test_accepts_string(self):
        self.assertTrue(cal.is_holiday("2024-10-01"))
        self.assertTrue(cal.is_workday("2024-10-08"))
        self.assertTrue(cal.is_holiday("2024/10/01"))
        self.assertTrue(cal.is_holiday("20241001"))

    def test_unsupported_type(self):
        self.assertRaises(NotImplementedError, cal.is_workday, 20241001)
        self.assertRaises(NotImplementedError, cal.is_workday, None)

    def test_out_of_range(self):
        self.assertRaises(NotImplementedError, cal.is_workday, datetime.date(2003, 1, 1))
        self.assertRaises(NotImplementedError, cal.is_holiday, datetime.date(2028, 1, 1))


class HolidayDetailTest(unittest.TestCase):
    def test_detail_english(self):
        on_holiday, name = cal.get_holiday_detail(datetime.date(2018, 4, 30))
        self.assertTrue(on_holiday)
        self.assertEqual(name, cal.Holiday.labour_day.value)

    def test_detail_chinese(self):
        on_holiday, name = cal.get_holiday_detail(datetime.date(2018, 4, 30), in_english=False)
        self.assertTrue(on_holiday)
        self.assertEqual(name, "劳动节")

    def test_detail_make_up_day(self):
        on_holiday, name = cal.get_holiday_detail(datetime.date(2024, 9, 29))
        self.assertFalse(on_holiday)
        self.assertEqual(name, "National Day")

    def test_detail_plain_day(self):
        on_holiday, name = cal.get_holiday_detail(datetime.date(2024, 10, 8))
        self.assertFalse(on_holiday)
        self.assertIsNone(name)

    def test_detail_plain_weekend(self):
        on_holiday, name = cal.get_holiday_detail(datetime.date(2024, 10, 19))
        self.assertTrue(on_holiday)
        self.assertIsNone(name)

    def test_detail_make_up_saturday(self):
        # 2024-10-12 is a Saturday but a make-up working day, not a plain weekend
        on_holiday, name = cal.get_holiday_detail(datetime.date(2024, 10, 12))
        self.assertFalse(on_holiday)
        self.assertEqual(name, "National Day")

    def test_holiday_name_chinese(self):
        self.assertEqual(cal.get_holiday_name(datetime.date(2025, 1, 1)), "元旦")
        self.assertEqual(cal.get_holiday_name(datetime.date(2015, 9, 3)), "中国人民抗日战争暨世界反法西斯战争胜利70周年纪念日")
        self.assertIsNone(cal.get_holiday_name(datetime.date(2025, 1, 6)))

    def test_holiday_namespace(self):
        self.assertEqual(cal.Holiday.national_day.value, "National Day")
        self.assertEqual(cal.Holiday.national_day.chinese, "国庆节")
        self.assertEqual(cal.Holiday.national_day.days, 3)
        self.assertIs(cal.Holiday("National Day"), cal.Holiday.national_day)
        self.assertIs(cal.Holiday("国庆节"), cal.Holiday.national_day)
        self.assertIn(cal.Holiday.labour_day.value, cal.Holiday)
        self.assertRaises(ValueError, cal.Holiday, "Nope")


class RangeApiTest(unittest.TestCase):
    def test_get_dates_inclusive(self):
        dates = cal.get_dates(datetime.date(2024, 10, 1), datetime.date(2024, 10, 3))
        self.assertEqual(len(dates), 3)
        self.assertEqual(dates[0], datetime.date(2024, 10, 1))
        self.assertEqual(dates[-1], datetime.date(2024, 10, 3))

    def test_get_holidays_with_weekends(self):
        holidays = cal.get_holidays(datetime.date(2024, 10, 1), datetime.date(2024, 10, 8))
        self.assertEqual(len(holidays), 7)  # 10-01 .. 10-06 weekend/holiday, 10-07 holiday, 10-08 works
        self.assertNotIn(datetime.date(2024, 10, 8), holidays)

    def test_get_holidays_without_weekends(self):
        # include_weekends=False keeps only legal holidays (调休 weekend days still count)
        holidays = cal.get_holidays(datetime.date(2024, 10, 1), datetime.date(2024, 10, 8), include_weekends=False)
        self.assertEqual(holidays, [datetime.date(2024, 10, day) for day in range(1, 8)])

    def test_get_workdays(self):
        workdays = cal.get_workdays(datetime.date(2024, 9, 28), datetime.date(2024, 9, 29))
        self.assertEqual(workdays, [datetime.date(2024, 9, 29)])

    def test_get_workdays_no_weekend(self):
        workdays = cal.get_workdays(datetime.date(2024, 10, 1), datetime.date(2024, 10, 9), include_weekends=False)
        self.assertNotIn(datetime.date(2024, 10, 5), workdays)
        self.assertIn(datetime.date(2024, 10, 8), workdays)

    def test_find_workday_forward(self):
        # next workday after 2024-10-07 (holiday) skipping the make-up weekend
        self.assertEqual(cal.find_workday(0, datetime.date(2024, 10, 7)), datetime.date(2024, 10, 8))

    def test_find_workday_same_day(self):
        self.assertEqual(cal.find_workday(0, datetime.date(2024, 10, 8)), datetime.date(2024, 10, 8))

    def test_find_workday_multiple(self):
        # "next workday" semantics: 9/27 -> 9/29(make-up) -> 9/30
        self.assertEqual(cal.find_workday(2, datetime.date(2024, 9, 27)), datetime.date(2024, 9, 30))

    def test_find_workday_backward(self):
        self.assertEqual(cal.find_workday(-1, datetime.date(2024, 10, 8)), datetime.date(2024, 9, 30))

    def test_find_workday_defaults_to_today(self):
        self.assertTrue(cal.is_workday(cal.find_workday()))


class SolarTermTest(unittest.TestCase):
    def test_known_terms_2024(self):
        terms = dict(cal.get_solar_terms(datetime.date(2024, 1, 1), datetime.date(2024, 12, 31)))
        self.assertEqual(terms[datetime.date(2024, 2, 4)], "立春")
        self.assertEqual(terms[datetime.date(2024, 4, 4)], "清明")
        self.assertEqual(terms[datetime.date(2024, 6, 21)], "夏至")
        self.assertEqual(terms[datetime.date(2024, 12, 21)], "冬至")

    def test_year_has_24_terms(self):
        terms = cal.get_solar_terms(datetime.date(2025, 1, 1), datetime.date(2025, 12, 31))
        self.assertEqual(len(terms), 24)
        names = [name for _date, name in terms]
        self.assertEqual(len(set(names)), 24)
        for name in names:
            self.assertTrue(name)
            self.assertEqual(len(name), 2, name)  # 节气中文名均为两字

    def test_offset_case(self):
        # 2026 Rain Water needs the -1 day correction
        terms = dict(cal.get_solar_terms(datetime.date(2026, 2, 1), datetime.date(2026, 2, 28)))
        self.assertEqual(terms[datetime.date(2026, 2, 18)], "雨水")

    def test_range_ordering(self):
        terms = cal.get_solar_terms(datetime.date(2020, 1, 1), datetime.date(2023, 12, 31))
        dates = [date for date, _name in terms]
        self.assertEqual(dates, sorted(dates))
        self.assertEqual(len(terms), 96)

    def test_rejects_old_year(self):
        self.assertRaises(NotImplementedError, cal.get_solar_terms, datetime.date(1899, 1, 1), datetime.date(1900, 1, 1))

    def test_accepts_strings(self):
        terms = cal.get_solar_terms("2024-01-01", "2024-01-31")
        self.assertEqual([name for _d, name in terms], ["小寒", "大寒"])


class DataIntegrityTest(unittest.TestCase):
    def test_supported_years(self):
        self.assertEqual(supported_years[0], 2004)
        self.assertEqual(supported_years[-1], 2027)
        self.assertEqual(len(supported_years), 24)

    def test_boundaries(self):
        self.assertEqual(min_date, datetime.date(2004, 1, 1))
        self.assertEqual(max_date, datetime.date(2027, 12, 31))

    def test_every_year_has_the_main_holidays(self):
        for year in supported_years:
            names = set()
            start = datetime.date(year, 1, 1)
            end = datetime.date(year, 12, 31)
            for date in cal.get_holidays(start, end, include_weekends=False):
                names.add(cal.holidays[date])
            self.assertIn(cal.Holiday.national_day.value, names, year)
            self.assertIn(cal.Holiday.spring_festival.value, names, year)
            self.assertIn(cal.Holiday.new_years_day.value, names, year)

    def test_holiday_and_workday_are_complementary(self):
        date = min_date
        while date <= max_date:
            self.assertNotEqual(cal.is_holiday(date), cal.is_workday(date), date)
            date += datetime.timedelta(days=1)

    def test_no_date_is_both_holiday_and_make_up_workday(self):
        overlap = set(cal.holidays.keys()) & set(cal.workdays.keys())
        self.assertEqual(overlap, set())

    def test_in_lieu_is_subset_of_holidays(self):
        for date in cal.in_lieu_days.keys():
            self.assertIn(date, cal.holidays)
            self.assertTrue(cal.is_holiday(date))

    def test_make_up_workdays_are_weekends(self):
        for date in cal.workdays.keys():
            self.assertGreater(date.weekday(), 3, date)

    def test_lazy_mapping_reads_like_a_dict(self):
        self.assertEqual(len(cal.holidays), 650)
        self.assertEqual(len(cal.workdays), 155)
        self.assertEqual(len(cal.in_lieu_days), 156)
        self.assertEqual(cal.holidays[min_date], cal.Holiday.new_years_day.value)
        self.assertIsNone(cal.holidays.get(datetime.date(2015, 1, 5)))
        self.assertEqual(len(cal.holidays.items()), 650)
        self.assertEqual(len(list(iter(cal.holidays))), 650)

    def test_workday_count_matches_weekday_rules(self):
        # Every legal holiday must be a holiday; every make-up day must work.
        for date in cal.holidays.keys():
            self.assertTrue(cal.is_holiday(date))
        for date in cal.workdays.keys():
            self.assertTrue(cal.is_workday(date))


class VersionTest(unittest.TestCase):
    def test_metadata(self):
        self.assertTrue(cal.__version__)
        self.assertEqual(cal.__license__, "MIT")

    def test_all_exports_resolve(self):
        for name in cal.__all__:
            self.assertTrue(hasattr(cal, name), name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
