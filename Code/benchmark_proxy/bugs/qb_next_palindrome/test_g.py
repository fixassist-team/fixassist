from qbugs.next_palindrome import next_palindrome
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(next_palindrome([1, 4, 9, 4, 1])) == [1, 5, 0, 5, 1]
    assert _n(next_palindrome([1, 3, 1])) == [1, 4, 1]
    assert _n(next_palindrome([4, 7, 2, 5, 5, 2, 7, 4])) == [4, 7, 2, 6, 6, 2, 7, 4]
    assert _n(next_palindrome([4, 7, 2, 5, 2, 7, 4])) == [4, 7, 2, 6, 2, 7, 4]
    assert _n(next_palindrome([9, 9, 9])) == [1, 0, 0, 1]
