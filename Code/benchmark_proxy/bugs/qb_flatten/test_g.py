from qbugs.flatten import flatten
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(flatten([[1, [], [2, 3]], [[4]], 5])) == [1, 2, 3, 4, 5]
    assert _n(flatten([[], [], [], [], []])) == []
    assert _n(flatten([[], [], 1, [], 1, [], []])) == [1, 1]
    assert _n(flatten([1, 2, 3, [[4]]])) == [1, 2, 3, 4]
    assert _n(flatten([1, 4, 6])) == [1, 4, 6]
    assert _n(flatten(['moe', 'curly', 'larry'])) == ['moe', 'curly', 'larry']
