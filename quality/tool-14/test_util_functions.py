# -*- coding: utf-8 -*-
from util_functions import clamp

def test_clamp():
    assert clamp(5, 0, 10) == 5
