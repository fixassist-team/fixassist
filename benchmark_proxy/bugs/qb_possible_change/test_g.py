from qbugs.possible_change import possible_change
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(possible_change([1, 4, 2], -7)) == 0
    assert _n(possible_change([1, 5, 10, 25], 11)) == 4
    assert _n(possible_change([1, 5, 10, 25], 75)) == 121
    assert _n(possible_change([1, 5, 10, 25], 34)) == 18
    assert _n(possible_change([1, 5, 10], 34)) == 16
    assert _n(possible_change([1, 5, 10, 25], 140)) == 568
