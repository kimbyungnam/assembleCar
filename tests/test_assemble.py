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


# --- select_* ---

SELECT_CASES = [
    # func_name, global_name, ans, expected_message
    ("select_car_type", "q0", 1, "차량 타입으로 Sedan을 선택하셨습니다."),
    ("select_car_type", "q0", 2, "차량 타입으로 SUV을 선택하셨습니다."),
    ("select_car_type", "q0", 3, "차량 타입으로 Truck을 선택하셨습니다."),
    ("select_car_type", "q0", 9, None),
    ("select_engine", "q1", 1, "GM 엔진을 선택하셨습니다."),
    ("select_engine", "q1", 2, "TOYOTA 엔진을 선택하셨습니다."),
    ("select_engine", "q1", 3, "WIA 엔진을 선택하셨습니다."),
    ("select_engine", "q1", 4, "고장난 엔진을 선택하셨습니다."),
    ("select_engine", "q1", 9, None),
    ("select_brake", "q2", 1, "MANDO 제동장치를 선택하셨습니다."),
    ("select_brake", "q2", 2, "CONTINENTAL 제동장치를 선택하셨습니다."),
    ("select_brake", "q2", 3, "BOSCH 제동장치를 선택하셨습니다."),
    ("select_brake", "q2", 9, None),
    ("select_steering", "q3", 1, "BOSCH 조향장치를 선택하셨습니다."),
    ("select_steering", "q3", 2, "MOBIS 조향장치를 선택하셨습니다."),
    ("select_steering", "q3", 9, None),
]


@pytest.mark.parametrize("func_name, global_name, ans, expected_message", SELECT_CASES)
def test_select_functions(func_name, global_name, ans, expected_message, capsys):
    func = getattr(assemble, func_name)

    func(ans)

    assert getattr(assemble, global_name) == ans
    captured = capsys.readouterr()
    if expected_message is None:
        assert captured.out == ""
    else:
        assert captured.out.strip() == expected_message
