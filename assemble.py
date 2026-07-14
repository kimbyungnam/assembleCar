import time
import sys
from dataclasses import dataclass

CLEAR_SCREEN = "\033[H\033[2J"

CarType_Q = 0
Engine_Q = 1
brakeSystem_Q = 2
SteeringSystem_Q = 3
Run_Test = 4

SEDAN = 1
SUV = 2
TRUCK = 3

GM = 1
TOYOTA = 2
WIA = 3

MANDO = 1
CONTINENTAL = 2
BOSCH_B = 3

BOSCH_S = 1
MOBIS = 2

@dataclass
class Option:
    code: int
    label: str
    menu_label: str = None
    display_name: str = None
    broken: bool = False

    def menu_text(self):
        return self.menu_label if self.menu_label is not None else self.label

    def display_text(self):
        return self.display_name if self.display_name is not None else self.label

@dataclass
class Category:
    field: str
    question: str
    options: dict
    has_back: bool
    select_template: str
    range_label: str
    display_label: str

# Adding a new car type / engine / brake / steering option only requires a new
# Option(...) entry in the relevant category below. Menu text, range validation,
# selection messages, and the produced-car summary all derive from this table.
CATEGORIES = {
    CarType_Q: Category(
        field="car_type",
        question="어떤 차량 타입을 선택할까요?",
        options={
            SEDAN: Option(SEDAN, "Sedan"),
            SUV: Option(SUV, "SUV"),
            TRUCK: Option(TRUCK, "Truck"),
        },
        has_back=False,
        select_template="차량 타입으로 {name}을 선택하셨습니다.",
        range_label="차량 타입은",
        display_label="Car Type",
    ),
    Engine_Q: Category(
        field="engine",
        question="어떤 엔진을 탑재할까요?",
        options={
            GM: Option(GM, "GM"),
            TOYOTA: Option(TOYOTA, "TOYOTA"),
            WIA: Option(WIA, "WIA"),
            4: Option(4, "고장난", menu_label="고장난 엔진", broken=True),
        },
        has_back=True,
        select_template="{name} 엔진을 선택하셨습니다.",
        range_label="엔진은",
        display_label="Engine",
    ),
    brakeSystem_Q: Category(
        field="brake",
        question="어떤 제동장치를 선택할까요?",
        options={
            MANDO: Option(MANDO, "MANDO", display_name="Mando"),
            CONTINENTAL: Option(CONTINENTAL, "CONTINENTAL", display_name="Continental"),
            BOSCH_B: Option(BOSCH_B, "BOSCH", display_name="Bosch"),
        },
        has_back=True,
        select_template="{name} 제동장치를 선택하셨습니다.",
        range_label="제동장치는",
        display_label="Brake",
    ),
    SteeringSystem_Q: Category(
        field="steering",
        question="어떤 조향장치를 선택할까요?",
        options={
            BOSCH_S: Option(BOSCH_S, "BOSCH", display_name="Bosch"),
            MOBIS: Option(MOBIS, "MOBIS", display_name="Mobis"),
        },
        has_back=True,
        select_template="{name} 조향장치를 선택하셨습니다.",
        range_label="조향장치는",
        display_label="Steering",
    ),
}

COMPATIBILITY_RULES = [
    (lambda s: s.car_type == SEDAN and s.brake == CONTINENTAL, "Sedan에는 Continental제동장치 사용 불가"),
    (lambda s: s.car_type == SUV and s.engine == TOYOTA, "SUV에는 TOYOTA엔진 사용 불가"),
    (lambda s: s.car_type == TRUCK and s.engine == WIA, "Truck에는 WIA엔진 사용 불가"),
    (lambda s: s.car_type == TRUCK and s.brake == MANDO, "Truck에는 Mando제동장치 사용 불가"),
    (lambda s: s.brake == BOSCH_B and s.steering != BOSCH_S, "Bosch제동장치에는 Bosch조향장치 이외 사용 불가"),
]

def _step_range(category):
    codes = category.options.keys()
    lo_display = min(codes)
    hi = max(codes)
    lo_actual = 0 if category.has_back else lo_display
    return lo_actual, hi, f"{category.range_label} {lo_display} ~ {hi} 범위만 선택 가능"

STEP_RANGES = {step: _step_range(category) for step, category in CATEGORIES.items()}
STEP_RANGES[Run_Test] = (0, 2, "Run 또는 Test 중 하나를 선택 필요")

CAR_ASCII_ART = [
    "        ______________",
    "       /|            |",
    "  ____/_|_____________|____",
    " |                      O  |",
    " '-(@)----------------(@)--'",
    "===============================",
]

@dataclass
class CarSelection:
    car_type: int = 0
    engine: int = 0
    brake: int = 0
    steering: int = 0

def delay(ms):
    t = ms / 1000.0
    time.sleep(t)

def clear():
    sys.stdout.write(CLEAR_SCREEN)
    sys.stdout.flush()

def show_menu(step):
    clear()
    if step == CarType_Q:
        for line in CAR_ASCII_ART:
            print(line)

    category = CATEGORIES.get(step)
    if category is not None:
        print(category.question)
        if category.has_back:
            print("0. 뒤로가기")
        for code in sorted(category.options):
            print(f"{code}. {category.options[code].menu_text()}")
    elif step == Run_Test:
        print("멋진 차량이 완성되었습니다.")
        print("0. 처음 화면으로 돌아가기")
        print("1. RUN")
        print("2. Test")
    print("===============================")

def is_valid_range(step, ans):
    if step not in STEP_RANGES:
        return True
    lo, hi, msg = STEP_RANGES[step]
    if ans < lo or ans > hi:
        print(f"ERROR :: {msg}")
        return False
    return True

def select(selection, category, ans):
    setattr(selection, category.field, ans)
    option = category.options.get(ans)
    if option is not None:
        print(category.select_template.format(name=option.label))

def select_car_type(selection, a):
    select(selection, CATEGORIES[CarType_Q], a)

def select_engine(selection, a):
    select(selection, CATEGORIES[Engine_Q], a)

def select_brake(selection, a):
    select(selection, CATEGORIES[brakeSystem_Q], a)

def select_steering(selection, a):
    select(selection, CATEGORIES[SteeringSystem_Q], a)

def is_valid_check(selection):
    return not any(rule(selection) for rule, _ in COMPATIBILITY_RULES)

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

def main():
    step = CarType_Q
    selection = CarSelection()
    while True:
        show_menu(step)
        buf = input("INPUT > ").strip()

        if buf == "exit":
            print("바이바이")
            break

        try:
            ans = int(buf)
        except:
            print("ERROR :: 숫자만 입력 가능")
            delay(800)
            continue

        if not is_valid_range(step, ans):
            delay(800)
            continue

        if ans == 0:
            if step == Run_Test:
                step = CarType_Q
            elif step > CarType_Q:
                step = step - 1
            continue

        if step == CarType_Q:
            select_car_type(selection, ans)
            delay(800)
            step = Engine_Q
        elif step == Engine_Q:
            select_engine(selection, ans)
            delay(800)
            step = brakeSystem_Q
        elif step == brakeSystem_Q:
            select_brake(selection, ans)
            delay(800)
            step = SteeringSystem_Q
        elif step == SteeringSystem_Q:
            select_steering(selection, ans)
            delay(800)
            step = Run_Test
        elif step == Run_Test:
            if ans == 1:
                run_produced_car(selection)
                delay(2000)
            elif ans == 2:
                print("Test...")
                delay(1500)
                test_produced_car(selection)
                delay(2000)

if __name__ == "__main__":
    main()
