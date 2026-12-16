from qbugs.shunting_yard import shunting_yard
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(shunting_yard([])) == []
    assert _n(shunting_yard([30])) == [30]
    assert _n(shunting_yard([10, '-', 5, '-', 2])) == [10, 5, '-', 2, '-']
    assert _n(shunting_yard([34, '-', 12, '/', 5])) == [34, 12, 5, '/', '-']
    assert _n(shunting_yard([4, '+', 9, '*', 9, '-', 10, '+', 13])) == [4, 9, 9, '*', '+', 10, '-', 13, '+']
    assert _n(shunting_yard([7, '*', 43, '-', 7, '+', 13, '/', 7])) == [7, 43, '*', 7, '-', 13, 7, '/', '+']
