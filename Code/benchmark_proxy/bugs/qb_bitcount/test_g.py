from qbugs.bitcount import bitcount
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(bitcount(127)) == 7
    assert _n(bitcount(128)) == 1
    assert _n(bitcount(3005)) == 9
    assert _n(bitcount(13)) == 3
    assert _n(bitcount(14)) == 3
    assert _n(bitcount(27)) == 4
