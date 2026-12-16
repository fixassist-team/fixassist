from qbugs.find_first_in_sorted import find_first_in_sorted
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 5)) == 2
    assert _n(find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 7)) == -1
    assert _n(find_first_in_sorted([3, 4, 5, 5, 5, 5, 6], 2)) == -1
    assert _n(find_first_in_sorted([3, 6, 7, 9, 9, 10, 14, 27], 14)) == 6
    assert _n(find_first_in_sorted([0, 1, 6, 8, 13, 14, 67, 128], 80)) == -1
    assert _n(find_first_in_sorted([0, 1, 6, 8, 13, 14, 67, 128], 67)) == 6
