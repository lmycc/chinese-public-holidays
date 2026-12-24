# -*- coding: utf-8 -*-
"""The 24 solar terms, and the astronomical shortcut used to date them.

Values and offsets follow the same Shouxing formula the reference package
uses. ``NamedValues`` replaces ``Enum`` so this imports on Python 2.7 / 3.2+.
"""
from __future__ import absolute_import, unicode_literals

from cn_calendar._named import NamedValue, NamedValues

__all__ = ["SolarTerm", "SolarTerms", "SOLAR_TERMS_C_NUMS", "SOLAR_TERMS_MONTH", "SOLAR_TERMS_DELTA"]


class SolarTerm(NamedValue):
    """One solar term; ``value`` is the English name, ``chinese`` the Hanzi."""


# (attribute name, English, Chinese)
_SOLAR_TERM_DEFS = (
    ("the_beginning_of_spring", "the Beginning of Spring", "立春"),
    ("rain_water", "Rain Water", "雨水"),
    ("the_waking_of_insects", "the Waking of Insects", "惊蛰"),
    ("the_spring_equinox", "the Spring Equinox", "春分"),
    ("pure_brightness", "Pure Brightness", "清明"),
    ("grain_rain", "Grain Rain", "谷雨"),
    ("the_beginning_of_summer", "the Beginning of Summer", "立夏"),
    ("lesser_fullness_of_grain", "Lesser Fullness of Grain", "小满"),
    ("grain_in_beard", "Grain in Beard", "芒种"),
    ("the_summer_solstice", "the Summer Solstice", "夏至"),
    ("lesser_heat", "Lesser Heat", "小暑"),
    ("greater_heat", "Greater Heat", "大暑"),
    ("the_beginning_of_autumn", "the Beginning of Autumn", "立秋"),
    ("the_end_of_heat", "the End of Heat", "处暑"),
    ("white_dew", "White Dew", "白露"),
    ("the_autumn_equinox", "the Autumn Equinox", "秋分"),
    ("code_dew", "Cold Dew", "寒露"),
    ("frost_descent", "Frost's Descent", "霜降"),
    ("the_beginning_of_winter", "the Beginning of Winter", "立冬"),
    ("lesser_snow", "Lesser Snow", "小雪"),
    ("greater_snow", "Greater Snow", "大雪"),
    ("the_winter_solstice", "the Winter Solstice", "冬至"),
    ("lesser_cold", "Lesser Cold", "小寒"),
    ("greater_cold", "Greater Cold", "大寒"),
)

SolarTerms = NamedValues("SolarTerms", SolarTerm, _SOLAR_TERM_DEFS)

# C constant per term: [20th century value, 21st century value]
SOLAR_TERMS_C_NUMS = {
    SolarTerms.the_beginning_of_spring: [4.6295, 3.87],
    SolarTerms.rain_water: [19.4599, 18.73],
    SolarTerms.the_waking_of_insects: [6.3926, 5.63],
    SolarTerms.the_spring_equinox: [21.4155, 20.646],
    SolarTerms.pure_brightness: [5.59, 4.81],
    SolarTerms.grain_rain: [20.888, 20.1],
    SolarTerms.the_beginning_of_summer: [6.318, 5.52],
    SolarTerms.lesser_fullness_of_grain: [21.86, 21.04],
    SolarTerms.grain_in_beard: [6.5, 5.678],
    SolarTerms.the_summer_solstice: [22.2, 21.37],
    SolarTerms.lesser_heat: [7.928, 7.108],
    SolarTerms.greater_heat: [23.65, 22.83],
    SolarTerms.the_beginning_of_autumn: [28.35, 7.5],
    SolarTerms.the_end_of_heat: [23.95, 23.13],
    SolarTerms.white_dew: [8.44, 7.646],
    SolarTerms.the_autumn_equinox: [23.822, 23.042],
    SolarTerms.code_dew: [9.098, 8.318],
    SolarTerms.frost_descent: [24.218, 23.438],
    SolarTerms.the_beginning_of_winter: [8.218, 7.438],
    SolarTerms.lesser_snow: [23.08, 22.36],
    SolarTerms.greater_snow: [7.9, 7.18],
    SolarTerms.the_winter_solstice: [22.6, 21.94],
    SolarTerms.lesser_cold: [6.11, 5.4055],
    SolarTerms.greater_cold: [20.84, 20.12],
}

# Which two terms fall in each month
SOLAR_TERMS_MONTH = {
    1: [SolarTerms.lesser_cold, SolarTerms.greater_cold],
    2: [SolarTerms.the_beginning_of_spring, SolarTerms.rain_water],
    3: [SolarTerms.the_waking_of_insects, SolarTerms.the_spring_equinox],
    4: [SolarTerms.pure_brightness, SolarTerms.grain_rain],
    5: [SolarTerms.the_beginning_of_summer, SolarTerms.lesser_fullness_of_grain],
    6: [SolarTerms.grain_in_beard, SolarTerms.the_summer_solstice],
    7: [SolarTerms.lesser_heat, SolarTerms.greater_heat],
    8: [SolarTerms.the_beginning_of_autumn, SolarTerms.the_end_of_heat],
    9: [SolarTerms.white_dew, SolarTerms.the_autumn_equinox],
    10: [SolarTerms.code_dew, SolarTerms.frost_descent],
    11: [SolarTerms.the_beginning_of_winter, SolarTerms.lesser_snow],
    12: [SolarTerms.greater_snow, SolarTerms.the_winter_solstice],
}

# A handful of years where the formula alone lands one day off
SOLAR_TERMS_DELTA = {
    (2026, SolarTerms.rain_water): -1,
    (2084, SolarTerms.the_spring_equinox): 1,
    (1911, SolarTerms.the_beginning_of_summer): 1,
    (2008, SolarTerms.lesser_fullness_of_grain): 1,
    (1902, SolarTerms.grain_in_beard): 1,
    (1928, SolarTerms.the_summer_solstice): 1,
    (1925, SolarTerms.lesser_heat): 1,
    (2016, SolarTerms.lesser_heat): 1,
    (1922, SolarTerms.greater_heat): 1,
    (2002, SolarTerms.the_beginning_of_autumn): 1,
    (1927, SolarTerms.white_dew): 1,
    (1942, SolarTerms.the_autumn_equinox): 1,
    (2089, SolarTerms.frost_descent): 1,
    (2089, SolarTerms.the_beginning_of_winter): 1,
    (1978, SolarTerms.lesser_snow): 1,
    (1954, SolarTerms.greater_snow): 1,
    (1918, SolarTerms.the_winter_solstice): -1,
    (2021, SolarTerms.the_winter_solstice): -1,
    (1982, SolarTerms.lesser_cold): 1,
    (2019, SolarTerms.lesser_cold): -1,
    (2000, SolarTerms.greater_cold): 1,
    (2082, SolarTerms.greater_cold): 1,
}

# These four terms sit in January/February but belong to the year ahead, so the
# formula divides (Y - 1) instead of Y.
_YEAR_SHIFT_TERMS = (
    SolarTerms.lesser_cold,
    SolarTerms.greater_cold,
    SolarTerms.the_beginning_of_spring,
    SolarTerms.rain_water,
)
