from assembler.models import CarSelection
from assembler.catalog import CarType_Q, Engine_Q, brakeSystem_Q, SteeringSystem_Q, Run_Test
from assembler.validation import is_valid_range, is_valid_check
from assembler.selection import select_car_type, select_engine, select_brake, select_steering
from assembler.display import CLEAR_SCREEN, clear, show_menu, delay
from assembler.operations import run_produced_car, test_produced_car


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
