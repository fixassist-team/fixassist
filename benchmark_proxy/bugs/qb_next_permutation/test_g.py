from qbugs.next_permutation import next_permutation
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(next_permutation([3, 2, 4, 1])) == [3, 4, 1, 2]
    assert _n(next_permutation([3, 5, 6, 2, 1])) == [3, 6, 1, 2, 5]
    assert _n(next_permutation([3, 5, 6, 2])) == [3, 6, 2, 5]
    assert _n(next_permutation([4, 5, 1, 7, 9])) == [4, 5, 1, 9, 7]
    assert _n(next_permutation([4, 5, 8, 7, 1])) == [4, 7, 1, 5, 8]
    assert _n(next_permutation([9, 5, 2, 6, 1])) == [9, 5, 6, 1, 2]
