from qbugs.levenshtein import levenshtein
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(levenshtein('electron', 'neutron')) == 3
    assert _n(levenshtein('kitten', 'sitting')) == 3
    assert _n(levenshtein('rosettacode', 'raisethysword')) == 8
    assert _n(levenshtein('abcdefg', 'gabcdef')) == 2
    assert _n(levenshtein('', '')) == 0
    assert _n(levenshtein('hello', 'olleh')) == 4
