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

CAR_TYPE_NAMES = {SEDAN: "Sedan", SUV: "SUV", TRUCK: "Truck"}
ENGINE_NAMES = {GM: "GM", TOYOTA: "TOYOTA", WIA: "WIA", 4: "고장난"}
BRAKE_NAMES = {MANDO: "MANDO", CONTINENTAL: "CONTINENTAL", BOSCH_B: "BOSCH"}
STEERING_NAMES = {BOSCH_S: "BOSCH", MOBIS: "MOBIS"}

ENGINE_DISPLAY_NAMES = {GM: "GM", TOYOTA: "TOYOTA", WIA: "WIA"}
BRAKE_DISPLAY_NAMES = {MANDO: "Mando", CONTINENTAL: "Continental", BOSCH_B: "Bosch"}
STEERING_DISPLAY_NAMES = {BOSCH_S: "Bosch", MOBIS: "Mobis"}

COMPATIBILITY_RULES = [
    (lambda s: s.car_type == SEDAN and s.brake == CONTINENTAL, "Sedan에는 Continental제동장치 사용 불가"),
    (lambda s: s.car_type == SUV and s.engine == TOYOTA, "SUV에는 TOYOTA엔진 사용 불가"),
    (lambda s: s.car_type == TRUCK and s.engine == WIA, "Truck에는 WIA엔진 사용 불가"),
    (lambda s: s.car_type == TRUCK and s.brake == MANDO, "Truck에는 Mando제동장치 사용 불가"),
    (lambda s: s.brake == BOSCH_B and s.steering != BOSCH_S, "Bosch제동장치에는 Bosch조향장치 이외 사용 불가"),
]

STEP_RANGES = {
    CarType_Q: (1, 3, "차량 타입은 1 ~ 3 범위만 선택 가능"),
    Engine_Q: (0, 4, "엔진은 1 ~ 4 범위만 선택 가능"),
    brakeSystem_Q: (0, 3, "제동장치는 1 ~ 3 범위만 선택 가능"),
    SteeringSystem_Q: (0, 2, "조향장치는 1 ~ 2 범위만 선택 가능"),
    Run_Test: (0, 2, "Run 또는 Test 중 하나를 선택 필요"),
}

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
        print("        ______________")
        print("       /|            |")
        print("  ____/_|_____________|____")
        print(" |                      O  |")
        print(" '-(@)----------------(@)--'")
        print("===============================")
        print("어떤 차량 타입을 선택할까요?")
        print("1. Sedan")
        print("2. SUV")
        print("3. Truck")
    elif step == Engine_Q:
        print("어떤 엔진을 탑재할까요?")
        print("0. 뒤로가기")
        print("1. GM")
        print("2. TOYOTA")
        print("3. WIA")
        print("4. 고장난 엔진")
    elif step == brakeSystem_Q:
        print("어떤 제동장치를 선택할까요?")
        print("0. 뒤로가기")
        print("1. MANDO")
        print("2. CONTINENTAL")
        print("3. BOSCH")
    elif step == SteeringSystem_Q:
        print("어떤 조향장치를 선택할까요?")
        print("0. 뒤로가기")
        print("1. BOSCH")
        print("2. MOBIS")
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

def select_car_type(selection, a):
    selection.car_type = a
    if a in CAR_TYPE_NAMES:
        print(f"차량 타입으로 {CAR_TYPE_NAMES[a]}을 선택하셨습니다.")

def select_engine(selection, a):
    selection.engine = a
    if a in ENGINE_NAMES:
        print(f"{ENGINE_NAMES[a]} 엔진을 선택하셨습니다.")

def select_brake(selection, a):
    selection.brake = a
    if a in BRAKE_NAMES:
        print(f"{BRAKE_NAMES[a]} 제동장치를 선택하셨습니다.")

def select_steering(selection, a):
    selection.steering = a
    if a in STEERING_NAMES:
        print(f"{STEERING_NAMES[a]} 조향장치를 선택하셨습니다.")

def is_valid_check(selection):
    return not any(rule(selection) for rule, _ in COMPATIBILITY_RULES)

def run_produced_car(selection):
    if not is_valid_check(selection):
        print("자동차가 동작되지 않습니다")
        return
    if selection.engine == 4:
        print("엔진이 고장나있습니다.")
        print("자동차가 움직이지 않습니다.")
        return

    if selection.car_type in CAR_TYPE_NAMES:
        print(f"Car Type : {CAR_TYPE_NAMES[selection.car_type]}")

    if selection.engine in ENGINE_DISPLAY_NAMES:
        print(f"Engine   : {ENGINE_DISPLAY_NAMES[selection.engine]}")

    if selection.brake in BRAKE_DISPLAY_NAMES:
        print(f"Brake    : {BRAKE_DISPLAY_NAMES[selection.brake]}")

    if selection.steering in STEERING_DISPLAY_NAMES:
        print(f"Steering : {STEERING_DISPLAY_NAMES[selection.steering]}")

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
