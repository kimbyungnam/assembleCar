import pytest

import assemble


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
    # func_name, selection_attr, ans, expected_message
    ("select_car_type", "car_type", 1, "차량 타입으로 Sedan을 선택하셨습니다."),
    ("select_car_type", "car_type", 2, "차량 타입으로 SUV을 선택하셨습니다."),
    ("select_car_type", "car_type", 3, "차량 타입으로 Truck을 선택하셨습니다."),
    ("select_car_type", "car_type", 9, None),
    ("select_engine", "engine", 1, "GM 엔진을 선택하셨습니다."),
    ("select_engine", "engine", 2, "TOYOTA 엔진을 선택하셨습니다."),
    ("select_engine", "engine", 3, "WIA 엔진을 선택하셨습니다."),
    ("select_engine", "engine", 4, "고장난 엔진을 선택하셨습니다."),
    ("select_engine", "engine", 9, None),
    ("select_brake", "brake", 1, "MANDO 제동장치를 선택하셨습니다."),
    ("select_brake", "brake", 2, "CONTINENTAL 제동장치를 선택하셨습니다."),
    ("select_brake", "brake", 3, "BOSCH 제동장치를 선택하셨습니다."),
    ("select_brake", "brake", 9, None),
    ("select_steering", "steering", 1, "BOSCH 조향장치를 선택하셨습니다."),
    ("select_steering", "steering", 2, "MOBIS 조향장치를 선택하셨습니다."),
    ("select_steering", "steering", 9, None),
]


@pytest.mark.parametrize("func_name, attr_name, ans, expected_message", SELECT_CASES)
def test_select_functions(func_name, attr_name, ans, expected_message, selection, capsys):
    func = getattr(assemble, func_name)

    func(selection, ans)

    assert getattr(selection, attr_name) == ans
    captured = capsys.readouterr()
    if expected_message is None:
        assert captured.out == ""
    else:
        assert captured.out.strip() == expected_message


# --- compatibility rules: is_valid_check / test_produced_car ---
# Shared table so both functions are proven to agree on the same rules.
# (car_type, engine, brake, steering, expected_valid, expected_fail_message)
COMPATIBILITY_CASES = [
    # each invalid case triggers exactly one rule, isolated from the others
    (1, 1, 2, 1, False, "Sedan에는 Continental제동장치 사용 불가"),  # Sedan + Continental
    (2, 2, 1, 1, False, "SUV에는 TOYOTA엔진 사용 불가"),  # SUV + Toyota
    (3, 3, 2, 1, False, "Truck에는 WIA엔진 사용 불가"),  # Truck + WIA
    (3, 1, 1, 1, False, "Truck에는 Mando제동장치 사용 불가"),  # Truck + Mando
    (1, 1, 3, 2, False, "Bosch제동장치에는 Bosch조향장치 이외 사용 불가"),  # Bosch brake + non-Bosch steering
    # valid combinations, one per car type plus a broken-engine case
    (1, 1, 1, 1, True, None),  # Sedan/GM/Mando/Bosch
    (2, 1, 3, 1, True, None),  # SUV/GM/Bosch/Bosch
    (3, 1, 3, 1, True, None),  # Truck/GM/Bosch/Bosch
    (1, 2, 1, 2, True, None),  # Sedan/Toyota/Mando/Mobis
    (2, 3, 1, 2, True, None),  # SUV/WIA/Mando/Mobis
    (3, 1, 2, 2, True, None),  # Truck/GM/Continental/Mobis
    (1, 4, 1, 1, True, None),  # broken engine (engine=4) is untouched by is_valid_check's rules
]


def _selection_from_case(car_type, engine, brake, steering):
    return assemble.CarSelection(car_type=car_type, engine=engine, brake=brake, steering=steering)


@pytest.mark.parametrize(
    "car_type, engine, brake, steering, expected_valid, expected_message", COMPATIBILITY_CASES
)
def test_is_valid_check(car_type, engine, brake, steering, expected_valid, expected_message, capsys):
    selection = _selection_from_case(car_type, engine, brake, steering)

    result = assemble.is_valid_check(selection)

    assert result is expected_valid
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize(
    "car_type, engine, brake, steering, expected_valid, expected_message", COMPATIBILITY_CASES
)
def test_test_produced_car(car_type, engine, brake, steering, expected_valid, expected_message, capsys):
    selection = _selection_from_case(car_type, engine, brake, steering)

    assemble.test_produced_car(selection)

    captured = capsys.readouterr().out.strip()
    if expected_valid:
        assert captured == "PASS"
    else:
        assert captured == f"FAIL\n{expected_message}"


# --- run_produced_car ---

CAR_TYPE_NAMES = {1: "Sedan", 2: "SUV", 3: "Truck"}
ENGINE_NAMES = {1: "GM", 2: "TOYOTA", 3: "WIA"}
BRAKE_NAMES = {1: "Mando", 2: "Continental", 3: "Bosch"}
STEERING_NAMES = {1: "Bosch", 2: "Mobis"}

INVALID_COMPATIBILITY_CASES = [c for c in COMPATIBILITY_CASES if not c[4]]
VALID_RUNNABLE_CASES = [c for c in COMPATIBILITY_CASES if c[4] and c[1] != 4]


@pytest.mark.parametrize(
    "car_type, engine, brake, steering, expected_valid, expected_message", INVALID_COMPATIBILITY_CASES
)
def test_run_produced_car_invalid_combo(
    car_type, engine, brake, steering, expected_valid, expected_message, capsys
):
    selection = _selection_from_case(car_type, engine, brake, steering)

    assemble.run_produced_car(selection)

    assert capsys.readouterr().out.strip() == "자동차가 동작되지 않습니다"


def test_run_produced_car_broken_engine(capsys):
    selection = _selection_from_case(1, 4, 1, 1)

    assemble.run_produced_car(selection)

    assert (
        capsys.readouterr().out.strip()
        == "엔진이 고장나있습니다.\n자동차가 움직이지 않습니다."
    )


@pytest.mark.parametrize(
    "car_type, engine, brake, steering, expected_valid, expected_message", VALID_RUNNABLE_CASES
)
def test_run_produced_car_valid_combo(
    car_type, engine, brake, steering, expected_valid, expected_message, capsys
):
    selection = _selection_from_case(car_type, engine, brake, steering)

    assemble.run_produced_car(selection)

    expected = (
        f"Car Type : {CAR_TYPE_NAMES[car_type]}\n"
        f"Engine   : {ENGINE_NAMES[engine]}\n"
        f"Brake    : {BRAKE_NAMES[brake]}\n"
        f"Steering : {STEERING_NAMES[steering]}\n"
        f"자동차가 동작됩니다."
    )
    assert capsys.readouterr().out.strip() == expected


# --- show_menu ---

MENU_BODIES = {
    0: [
        "        ______________",
        "       /|            |",
        "  ____/_|_____________|____",
        " |                      O  |",
        " '-(@)----------------(@)--'",
        "===============================",
        "어떤 차량 타입을 선택할까요?",
        "1. Sedan",
        "2. SUV",
        "3. Truck",
    ],
    1: [
        "어떤 엔진을 탑재할까요?",
        "0. 뒤로가기",
        "1. GM",
        "2. TOYOTA",
        "3. WIA",
        "4. 고장난 엔진",
    ],
    2: [
        "어떤 제동장치를 선택할까요?",
        "0. 뒤로가기",
        "1. MANDO",
        "2. CONTINENTAL",
        "3. BOSCH",
    ],
    3: [
        "어떤 조향장치를 선택할까요?",
        "0. 뒤로가기",
        "1. BOSCH",
        "2. MOBIS",
    ],
    4: [
        "멋진 차량이 완성되었습니다.",
        "0. 처음 화면으로 돌아가기",
        "1. RUN",
        "2. Test",
    ],
}


@pytest.mark.parametrize("step", sorted(MENU_BODIES))
def test_show_menu(step, capsys):
    assemble.show_menu(step)

    expected = (
        assemble.CLEAR_SCREEN
        + "\n".join(MENU_BODIES[step] + ["==============================="])
        + "\n"
    )
    assert capsys.readouterr().out == expected


def test_show_menu_unknown_step_prints_header_and_footer_only(capsys):
    assemble.show_menu(99)

    expected = assemble.CLEAR_SCREEN + "===============================\n"
    assert capsys.readouterr().out == expected


# --- main() end-to-end (input mocked, delay stubbed out) ---


def _menu_screen(step):
    return (
        assemble.CLEAR_SCREEN
        + "\n".join(MENU_BODIES[step] + ["==============================="])
        + "\n"
    )


def _run_main(monkeypatch, inputs):
    iterator = iter(inputs)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(iterator))
    monkeypatch.setattr(assemble, "delay", lambda ms: None)
    assemble.main()


def test_main_exits_immediately(monkeypatch, capsys):
    _run_main(monkeypatch, ["exit"])

    expected = _menu_screen(0) + "바이바이\n"
    assert capsys.readouterr().out == expected


def test_main_rejects_invalid_input_then_allows_back_navigation(monkeypatch, capsys):
    _run_main(monkeypatch, ["abc", "5", "1", "0", "exit"])

    expected = (
        _menu_screen(0)
        + "ERROR :: 숫자만 입력 가능\n"
        + _menu_screen(0)
        + "ERROR :: 차량 타입은 1 ~ 3 범위만 선택 가능\n"
        + _menu_screen(0)
        + "차량 타입으로 Sedan을 선택하셨습니다.\n"
        + _menu_screen(1)
        + _menu_screen(0)
        + "바이바이\n"
    )
    assert capsys.readouterr().out == expected


def test_main_full_flow_run_then_test_then_back_then_exit(monkeypatch, capsys):
    _run_main(monkeypatch, ["1", "1", "1", "1", "1", "2", "0", "exit"])

    expected = (
        _menu_screen(0)
        + "차량 타입으로 Sedan을 선택하셨습니다.\n"
        + _menu_screen(1)
        + "GM 엔진을 선택하셨습니다.\n"
        + _menu_screen(2)
        + "MANDO 제동장치를 선택하셨습니다.\n"
        + _menu_screen(3)
        + "BOSCH 조향장치를 선택하셨습니다.\n"
        + _menu_screen(4)
        + "Car Type : Sedan\n"
        + "Engine   : GM\n"
        + "Brake    : Mando\n"
        + "Steering : Bosch\n"
        + "자동차가 동작됩니다.\n"
        + _menu_screen(4)
        + "Test...\n"
        + "PASS\n"
        + _menu_screen(4)
        + _menu_screen(0)
        + "바이바이\n"
    )
    assert capsys.readouterr().out == expected
