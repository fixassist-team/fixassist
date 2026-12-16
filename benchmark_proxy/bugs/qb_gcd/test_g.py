from qbugs.gcd import gcd
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(gcd(17, 0)) == 17
    assert _n(gcd(13, 13)) == 13
    assert _n(gcd(37, 600)) == 1
    assert _n(gcd(20, 100)) == 20
    assert _n(gcd(624129, 2061517)) == 18913
    assert _n(gcd(3, 12)) == 3
