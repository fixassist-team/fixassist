from qbugs.longest_common_subsequence import longest_common_subsequence
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(longest_common_subsequence('headache', 'pentadactyl')) == 'eadac'
    assert _n(longest_common_subsequence('daenarys', 'targaryen')) == 'aary'
    assert _n(longest_common_subsequence('XMJYAUZ', 'MZJAWXU')) == 'MJAU'
    assert _n(longest_common_subsequence('thisisatest', 'testing123testing')) == 'tsitest'
    assert _n(longest_common_subsequence('1234', '1224533324')) == '1234'
    assert _n(longest_common_subsequence('abcbdab', 'bdcaba')) == 'bcba'
