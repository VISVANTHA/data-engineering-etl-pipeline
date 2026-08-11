# -*- coding: utf-8 -*-
from mcdc_decision import decide

def test_decide():
    assert decide(True, True, False) == "yes"
