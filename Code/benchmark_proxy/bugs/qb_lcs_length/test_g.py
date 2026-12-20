from qbugs.lcs_length import lcs_length
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(lcs_length('witch', 'sandwich')) == 2
    assert _n(lcs_length('meow', 'homeowner')) == 4
    assert _n(lcs_length('fun', '')) == 0
    assert _n(lcs_length('fun', 'function')) == 3
    assert _n(lcs_length('cyborg', 'cyber')) == 3
    assert _n(lcs_length('physics', 'physics')) == 7
