from qbugs.kth import kth
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(kth([1, 2, 3, 4, 5, 6, 7], 4)) == 5
    assert _n(kth([3, 6, 7, 1, 6, 3, 8, 9], 5)) == 7
    assert _n(kth([3, 6, 7, 1, 6, 3, 8, 9], 2)) == 3
    assert _n(kth([2, 6, 8, 3, 5, 7], 0)) == 2
    assert _n(kth([34, 25, 7, 1, 9], 4)) == 34
    assert _n(kth([45, 2, 6, 8, 42, 90, 322], 1)) == 6
