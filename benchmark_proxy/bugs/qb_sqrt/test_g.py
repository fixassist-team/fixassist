from qbugs.sqrt import sqrt
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(sqrt(2, 0.01)) == 1.4166666666666665
    assert _n(sqrt(2, 0.5)) == 1.5
    assert _n(sqrt(2, 0.3)) == 1.5
    assert _n(sqrt(4, 0.2)) == 2
    assert _n(sqrt(170, 0.03)) == 13.038404876679632
