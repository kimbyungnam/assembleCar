import pytest


@pytest.fixture(autouse=True)
def reset_globals():
    import assemble

    assemble.q0 = assemble.q1 = assemble.q2 = assemble.q3 = assemble.q4 = 0
    yield
    assemble.q0 = assemble.q1 = assemble.q2 = assemble.q3 = assemble.q4 = 0
