from qbugs.sieve import sieve
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(sieve(1)) == []
    assert _n(sieve(2)) == [2]
    assert _n(sieve(4)) == [2, 3]
    assert _n(sieve(7)) == [2, 3, 5, 7]
    assert _n(sieve(20)) == [2, 3, 5, 7, 11, 13, 17, 19]
    assert _n(sieve(50)) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
