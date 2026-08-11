# -*- coding: utf-8 -*-
from frontend.version_info import validate_frontend_version


def test_frontend_version_helper():
    expected, actual, ok = validate_frontend_version()
    assert expected
    assert actual
    assert isinstance(ok, bool)
