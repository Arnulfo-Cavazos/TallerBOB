from server import handle_calc


def test_api_add():
    status, body = handle_calc({"op": ["add"], "a": ["2"], "b": ["3"]})
    assert status == 200
    assert body["result"] == 5


def test_api_divide_by_zero_is_400():
    status, body = handle_calc({"op": ["divide"], "a": ["1"], "b": ["0"]})
    assert status == 400
    assert "error" in body


def test_api_unknown_op():
    status, _ = handle_calc({"op": ["pow"], "a": ["1"], "b": ["2"]})
    assert status == 400


def test_api_non_numeric():
    status, _ = handle_calc({"op": ["add"], "a": ["x"], "b": ["2"]})
    assert status == 400
