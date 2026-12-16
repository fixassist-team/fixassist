from qbugs.pascal import pascal
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(pascal(1)) == [[1]]
    assert _n(pascal(2)) == [[1], [1, 1]]
    assert _n(pascal(3)) == [[1], [1, 1], [1, 2, 1]]
    assert _n(pascal(4)) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1]]
    assert _n(pascal(5)) == [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]
