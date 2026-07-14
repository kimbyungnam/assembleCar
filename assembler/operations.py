from assembler.catalog import CATEGORIES, CarType_Q, Engine_Q, brakeSystem_Q, SteeringSystem_Q, COMPATIBILITY_RULES
from assembler.validation import is_valid_check


def run_produced_car(selection):
    if not is_valid_check(selection):
        print("자동차가 동작되지 않습니다")
        return

    engine_option = CATEGORIES[Engine_Q].options.get(selection.engine)
    if engine_option is not None and engine_option.broken:
        print("엔진이 고장나있습니다.")
        print("자동차가 움직이지 않습니다.")
        return

    for step in (CarType_Q, Engine_Q, brakeSystem_Q, SteeringSystem_Q):
        category = CATEGORIES[step]
        option = category.options.get(getattr(selection, category.field))
        if option is not None:
            print(f"{category.display_label:<8} : {option.display_text()}")

    print("자동차가 동작됩니다.")


def test_produced_car(selection):
    for rule, message in COMPATIBILITY_RULES:
        if rule(selection):
            print(f"FAIL\n{message}")
            return
    print("PASS")
