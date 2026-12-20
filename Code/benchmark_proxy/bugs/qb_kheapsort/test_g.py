from qbugs.kheapsort import kheapsort
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(kheapsort([1, 2, 3, 4, 5], 0)) == [1, 2, 3, 4, 5]
    assert _n(kheapsort([3, 2, 1, 5, 4], 2)) == [1, 2, 3, 4, 5]
    assert _n(kheapsort([5, 4, 3, 2, 1], 4)) == [1, 2, 3, 4, 5]
    assert _n(kheapsort([3, 12, 5, 1, 6], 3)) == [1, 3, 5, 6, 12]
