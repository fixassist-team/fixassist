from qbugs.find_in_sorted import find_in_sorted
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(find_in_sorted([3, 4, 5, 5, 5, 5, 6], 5)) == 3
    assert _n(find_in_sorted([1, 2, 3, 4, 6, 7, 8], 5)) == -1
    assert _n(find_in_sorted([1, 2, 3, 4, 6, 7, 8], 4)) == 3
    assert _n(find_in_sorted([2, 4, 6, 8, 10, 12, 14, 16, 18, 20], 18)) == 8
    assert _n(find_in_sorted([3, 5, 6, 7, 8, 9, 12, 13, 14, 24, 26, 27], 0)) == -1
    assert _n(find_in_sorted([3, 5, 6, 7, 8, 9, 12, 12, 14, 24, 26, 27], 12)) == 6
