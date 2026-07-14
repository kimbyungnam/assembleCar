from assembler.catalog import CarType_Q, Engine_Q, brakeSystem_Q, SteeringSystem_Q, CATEGORIES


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
