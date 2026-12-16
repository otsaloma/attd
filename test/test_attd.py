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

import copy
import pytest

from attd import AttributeDict
from attd import FallbackAttributeDict

class TestAttributeDict:

    def setup_method(self, method):
        self.ad = AttributeDict()

    def test___delattr__(self):
        self.ad.test = 1
        assert "test" in self.ad
        assert hasattr(self.ad, "test")
        del self.ad.test
        assert "test" not in self.ad
        assert not hasattr(self.ad, "test")

    def test___delattr___missing(self):
        with pytest.raises(AttributeError) as exc:
            del self.ad.missing
        assert str(exc.value) == (
            "'AttributeDict' object has no attribute 'missing'")
        assert exc.value.name == "missing"
        assert exc.value.obj is self.ad
        assert exc.value.__suppress_context__

    def test___getattr__(self):
        self.ad.test = 1
        assert self.ad.test == 1
        assert self.ad.test is self.ad["test"]

    def test___getattr___missing(self):
        with pytest.raises(AttributeError) as exc:
            _ = self.ad.missing
        assert str(exc.value) == (
            "'AttributeDict' object has no attribute 'missing'")
        assert exc.value.name == "missing"
        assert exc.value.obj is self.ad
        assert exc.value.__suppress_context__

    def test___init___nested(self):
        s = {1, 2}
        test = AttributeDict(a=[{"b": 1}], c=({"d": [{"e": 1}]},), s=s)
        assert test.a[0].b == 1
        assert isinstance(test.c, tuple)
        assert test.c[0].d[0].e == 1
        assert test.s == s
        assert test.s is not s

    def test___ior__(self):
        self.ad |= {"test": {"nested": 1}}
        assert self.ad.test.nested == 1

    def test___or__(self):
        test = self.ad | {"test": {"nested": 1}}
        assert isinstance(test, AttributeDict)
        assert test.test.nested == 1
        assert "test" not in self.ad

    def test___ror__(self):
        self.ad.a = 1
        test = {"a": 0, "test": {"nested": 1}} | self.ad
        assert isinstance(test, AttributeDict)
        assert test.test.nested == 1
        assert test.a == 1

    def test___setattr__(self):
        self.ad.test = 1
        assert self.ad.test == 1
        assert self.ad.test is self.ad["test"]

    def test___setattr___conflict(self):
        self.ad.items = []
        assert callable(self.ad.items)

    def test___setattr___nested(self):
        self.ad.test = {"test": {"nested": 1}}
        assert self.ad.test.test.nested == 1

    def test___setitem__(self):
        self.ad["test"] = 1
        assert self.ad["test"] == 1
        assert self.ad.test is self.ad["test"]

    def test_copy(self):
        self.ad.a = 1
        self.ad.b = "test"
        self.ad.c = AttributeDict()
        self.ad.c.d = 1
        self.ad.c.e = "test"
        self.ad.f = [1, 2]
        adc = self.ad.copy()
        assert isinstance(adc, AttributeDict)
        assert isinstance(adc.c, AttributeDict)
        assert adc == self.ad
        assert adc is not self.ad
        assert adc.c == self.ad.c
        assert adc.c is self.ad.c
        assert adc.f is self.ad.f

    def test_copy_copy(self):
        self.ad.a = 1
        self.ad.b = "test"
        self.ad.c = AttributeDict()
        self.ad.c.d = 1
        self.ad.c.e = "test"
        adc = copy.copy(self.ad)
        assert isinstance(adc, AttributeDict)
        assert isinstance(adc.c, AttributeDict)
        assert adc == self.ad
        assert adc is not self.ad
        assert adc.c == self.ad.c
        assert adc.c is self.ad.c

    def test_deepcopy(self):
        self.ad.a = 1
        self.ad.b = "test"
        self.ad.c = AttributeDict()
        self.ad.c.d = 1
        self.ad.c.e = "test"
        self.ad.f = [AttributeDict(g=1)]
        adc = copy.deepcopy(self.ad)
        assert isinstance(adc, AttributeDict)
        assert isinstance(adc.c, AttributeDict)
        assert isinstance(adc.f[0], AttributeDict)
        assert adc == self.ad
        assert adc is not self.ad
        assert adc.c == self.ad.c
        assert adc.c is not self.ad.c
        assert adc.f[0] is not self.ad.f[0]

    def test_deepcopy_recursive(self):
        self.ad.a = self.ad
        adc = copy.deepcopy(self.ad)
        assert adc.a is adc

    def test_setdefault(self):
        assert self.ad.setdefault("test", 1) == 1
        assert self.ad["test"] == 1
        assert self.ad.test is self.ad["test"]
        assert self.ad.setdefault("test", 2) == 1
        assert self.ad["test"] == 1

    def test_setdefault_nested(self):
        self.ad.setdefault("test", {"test": {"nested": 1}})
        assert self.ad.test.test.nested == 1

    def test_update(self):
        self.ad.update({"test": 1})
        assert self.ad["test"] == 1
        assert self.ad.test is self.ad["test"]

    def test_update_nested(self):
        self.ad.update({"test": {"nested": 1}})
        assert self.ad.test.nested == 1

    def test_from_json(self):
        test = AttributeDict.from_json('{"test": [{"nested": 1}]}')
        assert isinstance(test, AttributeDict)
        assert test == {"test": [{"nested": 1}]}
        assert test.test[0].nested == 1

    def test_from_json_object_hook(self):
        test = AttributeDict.from_json(
            '{"test": {"nested": 1}}', object_hook=dict)
        assert isinstance(test, AttributeDict)
        assert test.test.nested == 1

    def test_to_json(self):
        self.ad.test = 1
        test = self.ad.to_json()
        test = AttributeDict.from_json(test)
        assert test == self.ad

class TestFallbackAttributeDict:

    def setup_method(self, method):
        self.ad = FallbackAttributeDict()

    def test___coerce(self):
        d = {"a": {"b": {"c": 1}}}
        ad = FallbackAttributeDict(d)
        assert ad.a.b.c == 1
        assert ad.a.b.d == {}
        assert ad.a.b.d.e == {}

    def test___getattr__(self):
        assert self.ad.a.b.c == {}

    def test___getitem__(self):
        assert self.ad["a"]["b"]["c"] == {}

    def test_from_json(self):
        test = FallbackAttributeDict.from_json('{"a": {"b": 1}}')
        assert isinstance(test, FallbackAttributeDict)
        assert isinstance(test.a, FallbackAttributeDict)
        assert test.a.b == 1
        assert test.a.c == {}
