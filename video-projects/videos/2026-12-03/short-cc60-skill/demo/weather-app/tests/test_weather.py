from weather import c_to_f, fetch_temp


def test_c_to_f():
    assert c_to_f(100) == 212


def test_fetch_pune():
    assert fetch_temp("Pune") == 24.0


def test_fetch_goa_in_f():
    assert c_to_f(fetch_temp("Goa")) == 86.0
