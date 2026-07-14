import assemble


def test_import_and_initial_globals():
    assert assemble.q0 == 0
    assert assemble.q1 == 0
    assert assemble.q2 == 0
    assert assemble.q3 == 0
    assert assemble.q4 == 0
