# -*- coding: utf-8 -*-

# Copyright (c) 2017 Osmo Salomaa
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.

"""Dictionary with attribute access to keys."""

import copy
import json

__all__ = ("AttributeDict", "FallbackAttributeDict")

__version__ = "1.2"

# JSON scalars for a common-case fast path
SCALARS = frozenset((bool, float, int, str, type(None)))

class AttributeDict(dict):

    """Dictionary with attribute access to keys."""

    __slots__ = ()

    def __init__(self, *args, **kwargs):
        dict.__init__(self, *args, **kwargs)
        for key, value in self.items():
            if type(value) in SCALARS: continue
            dict.__setitem__(self, key, self.__coerce(value))

    def __coerce(self, value):
        if isinstance(value, self.__class__):
            # Assume all children are AttributeDicts as well.
            # This allows us to do a fast AttributeDict(x) to
            # ensure that we have attribute access.
            return value
        if isinstance(value, dict):
            new = dict.__new__(self.__class__)
            dict.update(new, value)
            for k, v in value.items():
                if type(v) in SCALARS: continue
                dict.__setitem__(new, k, self.__coerce(v))
            return new
        if isinstance(value, list):
            return [
                x if type(x) in SCALARS
                else self.__coerce(x) for x in value]
        if isinstance(value, tuple):
            return tuple([
                x if type(x) in SCALARS
                else self.__coerce(x) for x in value])
        if isinstance(value, set):
            # Sets can't contain dicts, which are unhashable,
            # so there's nothing to coerce, only copy.
            return set(value)
        return value

    def __copy__(self):
        return self.copy()

    def __deepcopy__(self, memo):
        new = dict.__new__(self.__class__)
        memo[id(self)] = new
        for key, value in self.items():
            dict.__setitem__(new, key, copy.deepcopy(value, memo))
        return new

    def __delattr__(self, name):
        try:
            del self[name]
        except KeyError:
            raise AttributeError(
                f"'{type(self).__name__}' object has no attribute '{name}'",
                name=name,
                obj=self,
            ) from None

    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(
                f"'{type(self).__name__}' object has no attribute '{name}'",
                name=name,
                obj=self,
            ) from None

    def __ior__(self, other):
        self.update(other)
        return self

    def __or__(self, other):
        if not isinstance(other, dict):
            return NotImplemented
        new = self.copy()
        new.update(other)
        return new

    def __ror__(self, other):
        if not isinstance(other, dict):
            return NotImplemented
        new = self.__class__(other)
        dict.update(new, self)
        return new

    def __setattr__(self, name, value):
        self[name] = value

    def __setitem__(self, key, value):
        if type(value) not in SCALARS:
            value = self.__coerce(value)
        dict.__setitem__(self, key, value)

    def copy(self):
        new = dict.__new__(self.__class__)
        dict.update(new, self)
        return new

    def setdefault(self, key, default=None):
        if key in self:
            return self[key]
        if type(default) not in SCALARS:
            default = self.__coerce(default)
        dict.__setitem__(self, key, default)
        return default

    def update(self, *args, **kwargs):
        other = self.__class__(*args, **kwargs)
        dict.update(self, other)

    # Non-standard methods:

    @classmethod
    def from_json(cls, string, **kwargs):
        def wrap(obj):
            # Called innermost first, so nested objects are
            # already wrapped and need no coercion.
            new = dict.__new__(cls)
            dict.update(new, obj)
            return new
        kwargs.setdefault("object_hook", wrap)
        obj = json.loads(string, **kwargs)
        if not isinstance(obj, dict):
            raise TypeError("Not a dictionary")
        return obj if isinstance(obj, cls) else cls(obj)

    def to_json(self, **kwargs):
        kwargs.setdefault("ensure_ascii", False)
        kwargs.setdefault("indent", 2)
        return json.dumps(self, **kwargs)

class FallbackAttributeDict(AttributeDict):

    """Attribute dictionary returning {} for missing keys."""

    __slots__ = ()

    def __missing__(self, key):
        return self.__class__()
