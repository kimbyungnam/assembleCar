from assembler.catalog import STEP_RANGES, COMPATIBILITY_RULES


def is_valid_range(step, ans):
    if step not in STEP_RANGES:
        return True
    lo, hi, msg = STEP_RANGES[step]
    if ans < lo or ans > hi:
        print(f"ERROR :: {msg}")
        return False
    return True


def is_valid_check(selection):
    return not any(rule(selection) for rule, _ in COMPATIBILITY_RULES)
