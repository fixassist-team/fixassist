from qbugs.bucketsort import bucketsort
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(bucketsort([], 14)) == []
    assert _n(bucketsort([3, 11, 2, 9, 1, 5], 12)) == [1, 2, 3, 5, 9, 11]
    assert _n(bucketsort([3, 2, 4, 2, 3, 5], 6)) == [2, 2, 3, 3, 4, 5]
    assert _n(bucketsort([1, 3, 4, 6, 4, 2, 9, 1, 2, 9], 10)) == [1, 1, 2, 2, 3, 4, 4, 6, 9, 9]
    assert _n(bucketsort([20, 19, 18, 17, 16, 15, 14, 13, 12, 11], 21)) == [11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
    assert _n(bucketsort([20, 21, 22, 23, 24, 25, 26, 27, 28, 29], 30)) == [20, 21, 22, 23, 24, 25, 26, 27, 28, 29]
