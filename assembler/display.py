import sys
import time

from assembler.catalog import CATEGORIES, CarType_Q, Run_Test, CAR_ASCII_ART

CLEAR_SCREEN = "\033[H\033[2J"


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
