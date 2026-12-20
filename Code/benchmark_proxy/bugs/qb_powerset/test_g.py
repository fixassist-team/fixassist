from qbugs.powerset import powerset
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(powerset(['a', 'b', 'c'])) == [[], ['c'], ['b'], ['b', 'c'], ['a'], ['a', 'c'], ['a', 'b'], ['a', 'b', 'c']]
    assert _n(powerset(['a', 'b'])) == [[], ['b'], ['a'], ['a', 'b']]
    assert _n(powerset(['a'])) == [[], ['a']]
    assert _n(powerset([])) == [[]]
    assert _n(powerset(['x', 'df', 'z', 'm'])) == [[], ['m'], ['z'], ['z', 'm'], ['df'], ['df', 'm'], ['df', 'z'], ['df', 'z', 'm'], ['x'], ['x', 'm'], ['x', 'z'], ['x', 'z', 'm'], ['x', 'df'], ['x', 'df', 'm'], ['x', 'df', 'z'], ['x', 'df', 'z', 'm']]
