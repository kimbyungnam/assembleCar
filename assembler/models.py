from dataclasses import dataclass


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


@dataclass
class CarSelection:
    car_type: int = 0
    engine: int = 0
    brake: int = 0
    steering: int = 0
