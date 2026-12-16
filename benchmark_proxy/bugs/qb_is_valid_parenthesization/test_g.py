from qbugs.is_valid_parenthesization import is_valid_parenthesization
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(is_valid_parenthesization('((()()))()')) == True
    assert _n(is_valid_parenthesization(')()(')) == False
    assert _n(is_valid_parenthesization('((')) == False
