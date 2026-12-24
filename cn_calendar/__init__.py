# -*- coding: utf-8 -*-
"""cn_calendar — 中国法定节假日 / 工作日判断，兼容老版本 Python。

仿照 ``chinesecalendar``（chinese_calendar 包）实现，对外 API 与其保持一致：

    import datetime
    from cn_calendar import is_holiday, is_workday, get_holiday_detail

    assert is_workday(datetime.date(2024, 10, 1)) is False
    on_holiday, name = get_holiday_detail(datetime.date(2024, 10, 1))
    assert on_holiday and name == "National Day"

与参考实现的差异（均为兼容性而做）：
* 不使用 ``enum``（Python 3.4+ 才有），``Holiday`` / ``SolarTerms`` 由内置的
  NamedValue 体系实现，仍可写 ``Holiday.national_day.value``；
* 无第三方依赖，Python 2.7 与全部 Python 3 版本（含 3.3/3.4/3.5/3.6 等 EOL
  版本）均可直接运行；
* 所有接受日期的函数额外支持 ``"2024-10-01"`` 这类字符串；
* 数据覆盖 2004–2027 年（含 2020 年春节延长），与参考包当前版本一致。
"""
from __future__ import absolute_import, unicode_literals

from cn_calendar.constants import (
    Holiday,
    holidays,
    in_lieu_days,
    max_date,
    min_date,
    supported_years,
    workdays,
)
from cn_calendar.solar_terms import SolarTerm, SolarTerms
from cn_calendar.utils import (
    find_workday,
    get_dates,
    get_holiday_detail,
    get_holiday_name,
    get_holidays,
    get_solar_terms,
    get_workdays,
    is_holiday,
    is_in_lieu,
    is_workday,
    parse_date,
)

__version__ = "2026.12.24"
__author__ = "Kbot"
__license__ = "MIT"

__all__ = [
    "Holiday",
    "holidays",
    "in_lieu_days",
    "workdays",
    "min_date",
    "max_date",
    "supported_years",
    "SolarTerm",
    "SolarTerms",
    "is_holiday",
    "is_in_lieu",
    "is_workday",
    "get_holiday_detail",
    "get_holiday_name",
    "get_solar_terms",
    "get_dates",
    "get_holidays",
    "get_workdays",
    "find_workday",
    "parse_date",
    "__version__",
]
