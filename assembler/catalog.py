from assembler.models import Category, Option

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
