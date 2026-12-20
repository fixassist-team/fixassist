from qbugs.max_sublist_sum import max_sublist_sum
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(max_sublist_sum([4, -5, 2, 1, -1, 3])) == 5
    assert _n(max_sublist_sum([0, -1, 2, -1, 3, -1, 0])) == 4
    assert _n(max_sublist_sum([3, 4, 5])) == 12
    assert _n(max_sublist_sum([4, -2, -8, 5, -2, 7, 7, 2, -6, 5])) == 19
    assert _n(max_sublist_sum([-4, -4, -5])) == 0
    assert _n(max_sublist_sum([-2, 1, -3, 4, -1, 2, 1, -5, 4])) == 6
