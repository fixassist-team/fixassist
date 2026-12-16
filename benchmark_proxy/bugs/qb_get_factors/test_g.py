from qbugs.get_factors import get_factors
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(get_factors(1)) == []
    assert _n(get_factors(100)) == [2, 2, 5, 5]
    assert _n(get_factors(101)) == [101]
    assert _n(get_factors(104)) == [2, 2, 2, 13]
    assert _n(get_factors(2)) == [2]
    assert _n(get_factors(3)) == [3]
