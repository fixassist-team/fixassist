from qbugs.rpn_eval import rpn_eval
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(rpn_eval([3.0, 5.0, '+', 2.0, '/'])) == 4.0
    assert _n(rpn_eval([2.0, 2.0, '+'])) == 4.0
    assert _n(rpn_eval([7.0, 4.0, '+', 3.0, '-'])) == 8.0
    assert _n(rpn_eval([1.0, 2.0, '*', 3.0, 4.0, '*', '+'])) == 14.0
    assert _n(rpn_eval([5.0, 9.0, 2.0, '*', '+'])) == 23.0
    assert _n(rpn_eval([5.0, 1.0, 2.0, '+', 4.0, '*', '+', 3.0, '-'])) == 14.0
