from qbugs.to_base import to_base
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(to_base(8227, 18)) == '1771'
    assert _n(to_base(73, 8)) == '111'
    assert _n(to_base(16, 19)) == 'G'
    assert _n(to_base(31, 16)) == '1F'
    assert _n(to_base(41, 2)) == '101001'
    assert _n(to_base(44, 5)) == '134'
