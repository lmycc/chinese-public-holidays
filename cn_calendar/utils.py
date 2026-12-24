# -*- coding: utf-8 -*-
"""Public helpers: is this day a workday, a holiday, a make-up day?

The function names and return shapes follow the reference ``chinese_calendar``
package, so existing call sites port over unchanged. Everything here is written
for the oldest interpreters we support: no f-strings, no keyword-only
arguments, no ``enum``, no ``datetime.date.fromisoformat``.
"""
from __future__ import absolute_import, unicode_literals

import datetime

from cn_calendar._named import text_type
from cn_calendar.constants import Holiday, holidays, in_lieu_days, max_date, min_date, workdays
from cn_calendar.solar_terms import (
    SOLAR_TERMS_C_NUMS,
    SOLAR_TERMS_DELTA,
    SOLAR_TERMS_MONTH,
    _YEAR_SHIFT_TERMS,
)

__all__ = [
    "is_holiday",
    "is_workday",
    "is_in_lieu",
    "get_holiday_detail",
    "get_holiday_name",
    "get_dates",
    "get_holidays",
    "get_workdays",
    "find_workday",
    "get_solar_terms",
    "parse_date",
]

_DATE_FORMATS = ("%Y-%m-%d", "%Y/%m/%d", "%Y%m%d", "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M:%S")


def _wrap_date(date):
    """
    transform datetime.datetime into datetime.date

    :type date: datetime.date | datetime.datetime
    :rtype: datetime.date
    """
    if isinstance(date, datetime.datetime):
        date = date.date()
    return date


def parse_date(value):
    """
    accept a date, a datetime or a plain string such as "2024-10-01".

    Old interpreters have no ``date.fromisoformat``, so the string forms are
    tried against a short list of common layouts.

    :type value: datetime.date | datetime.datetime | str | unicode
    :rtype: datetime.date
    """
    if isinstance(value, (datetime.date, datetime.datetime)):
        return _wrap_date(value)
    if isinstance(value, (bytes,)) or hasattr(value, "encode"):
        text = value.decode("utf-8") if isinstance(value, bytes) else text_type(value)
        text = text.strip()
        for fmt in _DATE_FORMATS:
            try:
                return datetime.datetime.strptime(text, fmt).date()
            except ValueError:
                continue
    raise TypeError("unsupported date value {}".format(value))


def _validate_date(*dates):
    """
    check if the date(s) is supported

    :type date: datetime.date | datetime.datetime | str
    :rtype: datetime.date | list[datetime.date]
    """
    if len(dates) != 1:
        return [_validate_single(one) for one in dates]
    return _validate_single(dates[0])


def _validate_single(value):
    try:
        date = _wrap_date(parse_date(value))
    except TypeError:
        raise NotImplementedError("unsupported type {}, expected type is datetime.date".format(type(value)))
    if not isinstance(date, datetime.date):
        raise NotImplementedError("unsupported type {}, expected type is datetime.date".format(type(date)))
    if not (min_date <= date <= max_date):
        raise NotImplementedError(
            "no available data for year {}, only year between [{}, {}] supported".format(
                date.year, min_date.year, max_date.year
            )
        )
    return date


def is_holiday(date):
    """
    check if one date is holiday in China.
    in other words, Chinese people get rest at that day.

    :type date: datetime.date | datetime.datetime | str
    :rtype: bool
    """
    return not is_workday(date)


def is_workday(date):
    """
    check if one date is workday in China.
    in other words, Chinese people works at that day.

    :type date: datetime.date | datetime.datetime | str
    :rtype: bool
    """
    date = _validate_date(date)

    weekday = date.weekday()
    return bool(date in workdays or (weekday <= 4 and date not in holidays))


def is_in_lieu(date):
    """
    check if one date is in lieu in China.
    in other words, Chinese people get rest at that day because of legal holiday.

    :type date: datetime.date | datetime.datetime | str
    :rtype: bool
    """
    return _validate_date(date) in in_lieu_days


def get_holiday_detail(date, in_english=True):
    """
    check if one date is holiday in China,
    and return the holiday name (None if it's a normal day)

    :type date: datetime.date | datetime.datetime | str
    :param in_english: return the English holiday name if True, otherwise the Chinese one
    :type in_english: bool
    :return: holiday bool indicator, and holiday name if it's holiday related day
    :rtype: (bool, str | None)
    """
    date = _validate_date(date)
    if date in workdays:
        on_holiday, name = False, workdays[date]
    elif date in holidays:
        on_holiday, name = True, holidays[date]
    else:
        return date.weekday() > 4, None
    return on_holiday, name if in_english else Holiday(name).chinese


def get_holiday_name(date):
    """
    the Chinese name of the holiday falling on a date, or None.

    Works for both a day off and a make-up working day, because both are tied
    to a holiday.

    :type date: datetime.date | datetime.datetime | str
    :rtype: str | None
    """
    date = _validate_date(date)
    name = holidays.get(date) or workdays.get(date)
    return Holiday(name).chinese if name else None


def get_dates(start, end):
    """
    get dates between start date and end date. (includes start date and end date)

    :type start: datetime.date | datetime.datetime | str
    :type end:  datetime.date | datetime.datetime | str
    :rtype: list[datetime.date]
    """
    start, end = _validate_date(start, end)
    delta_days = (end - start).days
    return [start + datetime.timedelta(days=delta) for delta in range(delta_days + 1)]


def get_holidays(start, end, include_weekends=True):
    """
    get holidays between start date and end date. (includes start date and end date)

    :type start: datetime.date | datetime.datetime | str
    :type end:  datetime.date | datetime.datetime | str
    :type include_weekends: bool
    :param include_weekends: False for excluding Saturdays and Sundays
    :rtype: list[datetime.date]
    """
    start, end = _validate_date(start, end)
    if include_weekends:
        return [date for date in get_dates(start, end) if is_holiday(date)]
    return [date for date in get_dates(start, end) if date in holidays]


def get_workdays(start, end, include_weekends=True):
    """
    get workdays between start date and end date. (includes start date and end date)

    :type start: datetime.date | datetime.datetime | str
    :type end:  datetime.date | datetime.datetime | str
    :type include_weekends: bool
    :param include_weekends: False for excluding Saturdays and Sundays
    :rtype: list[datetime.date]
    """
    start, end = _validate_date(start, end)
    if include_weekends:
        return [date for date in get_dates(start, end) if is_workday(date)]
    return [date for date in get_dates(start, end) if is_workday(date) and date.weekday() < 5]


def find_workday(delta_days=0, date=None):
    """
    find the workday after {delta_days} days.

    :type delta_days: int
    :param delta_days: 0 means next workday (includes today), -1 means previous workday.
    :type date: datetime.date | datetime.datetime | str
    :param: the start point
    :rtype: datetime.date
    """
    date = _validate_date(date or datetime.date.today())
    if delta_days >= 0:
        delta_days += 1
    sign = 1 if delta_days >= 0 else -1
    for _ in range(abs(delta_days)):
        if delta_days < 0 or _:
            date += datetime.timedelta(days=sign)
        while not is_workday(date):
            date += datetime.timedelta(days=sign)
    return date


def _quarter(value):
    """int(value / 4) truncating toward zero, identically on Python 2 and 3."""
    return int(value / 4.0)


def get_solar_terms(start, end):
    """
    生成 24 节气
    通用寿星公式： https://www.jianshu.com/p/1f814c6bb475

    通式寿星公式：[Y×D+C]-L
    []里面取整数； Y=年数的后2位数； D=0.2422； L=Y/4，小寒、大寒、立春、雨水的 L=(Y-1)/4

    :type start: datetime.date | datetime.datetime | str
    :param start: 开始日期
    :type end: datetime.date | datetime.datetime | str
    :param end: 结束日期
    :rtype: list[(datetime.date, str)]
    """
    start, end = _wrap_date(parse_date(start)), _wrap_date(parse_date(end))
    if not 1900 <= start.year <= 2100 or not 1900 <= end.year <= 2100:
        raise NotImplementedError("only year between [1900, 2100] supported")
    if start > end:
        raise ValueError("start date {} is after end date {}".format(start, end))
    D = 0.2422
    result = []
    year, month = start.year, start.month
    while year < end.year or (year == end.year and month <= end.month):
        # 按月计算节气
        for solar_term in SOLAR_TERMS_MONTH[month]:
            nums = SOLAR_TERMS_C_NUMS[solar_term]
            C = nums[0] if year < 2000 else nums[1]
            # 2000 年的小寒、大寒、立春、雨水按照 20 世纪的 C 值来算
            if year == 2000 and solar_term in _YEAR_SHIFT_TERMS:
                C = nums[0]
            Y = year % 100
            L = _quarter((Y - 1) if solar_term in _YEAR_SHIFT_TERMS else Y)
            day = int(Y * D + C) - L
            # 计算偏移量
            delta = SOLAR_TERMS_DELTA.get((year, solar_term))
            if delta:
                day += delta
            _date = datetime.date(year, month, day)
            if _date < start or _date > end:
                continue
            result.append((_date, solar_term.chinese))
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1
    return result
