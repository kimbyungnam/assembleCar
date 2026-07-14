import pytest

import assemble


@pytest.fixture
def selection():
    return assemble.CarSelection()
