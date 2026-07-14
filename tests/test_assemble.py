import pytest

import assemble


def test_import_and_initial_globals():
    assert assemble.q0 == 0
    assert assemble.q1 == 0
    assert assemble.q2 == 0
    assert assemble.q3 == 0
    assert assemble.q4 == 0


# --- is_valid_range ---

VALID_RANGE_CASES = [
    # step, ans, expected
    (0, 1, True),
    (0, 2, True),
    (0, 3, True),
    (0, 0, False),
    (0, 4, False),
    (1, 0, True),
    (1, 1, True),
    (1, 4, True),
    (1, -1, False),
    (1, 5, False),
    (2, 0, True),
    (2, 3, True),
    (2, -1, False),
    (2, 4, False),
    (3, 0, True),
    (3, 2, True),
    (3, -1, False),
    (3, 3, False),
    (4, 0, True),
    (4, 2, True),
    (4, -1, False),
    (4, 3, False),
]

RANGE_ERROR_MESSAGES = {
    0: "ERROR :: 차량 타입은 1 ~ 3 범위만 선택 가능",
    1: "ERROR :: 엔진은 1 ~ 4 범위만 선택 가능",
    2: "ERROR :: 제동장치는 1 ~ 3 범위만 선택 가능",
    3: "ERROR :: 조향장치는 1 ~ 2 범위만 선택 가능",
    4: "ERROR :: Run 또는 Test 중 하나를 선택 필요",
}


@pytest.mark.parametrize("step, ans, expected", VALID_RANGE_CASES)
def test_is_valid_range(step, ans, expected, capsys):
    result = assemble.is_valid_range(step, ans)

    assert result is expected
    captured = capsys.readouterr()
    if expected:
        assert captured.out == ""
    else:
        assert captured.out.strip() == RANGE_ERROR_MESSAGES[step]


def test_is_valid_range_unknown_step_is_always_valid(capsys):
    result = assemble.is_valid_range(5, 999)

    assert result is True
    assert capsys.readouterr().out == ""
