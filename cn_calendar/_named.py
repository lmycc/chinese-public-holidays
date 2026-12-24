# -*- coding: utf-8 -*-
"""A dependency free stand-in for the parts of ``enum`` this package needs.

The reference implementation uses ``Enum``, which means ``import enum``. That
module only exists from Python 3.4 onwards, so on Python 2.7 or 3.2/3.3 users
have to install the ``enum34`` backport. ``NamedValue`` gives us the same read
(``Holiday.national_day.value``) without any import that could fail.

Only ``str``/``unicode`` handling differs between the two interpreter families,
so that is isolated here as well.
"""
from __future__ import absolute_import, unicode_literals

__all__ = ["NamedValue", "NamedValues", "text_type"]

try:  # pragma: no cover - trivial interpreter branch
    text_type = unicode  # noqa: F821 - only reachable on Python 2
except NameError:  # pragma: no cover - Python 3
    text_type = str


class NamedValue(object):
    """One member of a named set: an English value plus a Chinese label.

    ``value`` matches the meaning of ``Enum.value``, so code ported from the
    reference package keeps reading the same.
    """

    __slots__ = ("name", "value", "chinese", "days")

    def __init__(self, name, value, chinese, days=0):
        self.name = name
        self.value = value
        self.chinese = chinese
        self.days = days

    def __str__(self):
        return self.value

    def __repr__(self):
        return "<%s.%s: %s>" % (self.__class__.__name__, self.name, self.value)

    def __hash__(self):
        return hash(self.name) ^ hash(self.value)

    def __eq__(self, other):
        if isinstance(other, NamedValue):
            return other.name == self.name and other.value == self.value
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result


class NamedValues(object):
    """Namespace of :class:`NamedValue` members, addressable by attribute.

    ``Holiday`` behaves like an Enum class for everything this package needs:
    attribute access, iteration, containment and ``Holiday("English value")``
    lookup. Instances are created eagerly so attribute access stays a plain
    attribute read.
    """

    def __init__(self, class_name, member_class, definitions):
        self._class_name = class_name
        self._members = []
        self._index = {}
        for definition in definitions:
            member = member_class(*definition)
            setattr(self, member.name, member)
            self._members.append(member)
            for key in (member.value, member.chinese, member.name):
                self._index[key] = member

    def __call__(self, value):
        try:
            return self._index[value]
        except KeyError:
            # repr keeps the message ASCII-safe on Python 2 even for str input
            raise ValueError("{0} is not a valid {1}".format(repr(value), self._class_name))

    def __iter__(self):
        return iter(self._members)

    def __len__(self):
        return len(self._members)

    def __contains__(self, value):
        return value in self._index

    def __repr__(self):
        return "<%s: %s>" % (self._class_name, ", ".join(m.name for m in self._members))

    @property
    def members(self):
        return tuple(self._members)
