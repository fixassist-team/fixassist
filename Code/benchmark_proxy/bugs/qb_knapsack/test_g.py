from qbugs.knapsack import knapsack
import types
def _n(x):
    return list(x) if isinstance(x, types.GeneratorType) else x

def test_qb():
    assert _n(knapsack(100, [[60, 10], [50, 8], [20, 4], [20, 4], [8, 3], [3, 2]])) == 19
    assert _n(knapsack(40, [[30, 10], [50, 5], [10, 20], [40, 25]])) == 30
    assert _n(knapsack(750, [[70, 135], [73, 139], [77, 149], [80, 150], [82, 156], [87, 163], [90, 173], [94, 184], [98, 192], [106, 201], [110, 210], [113, 214], [115, 221], [118, 229], [120, 240]])) == 1458
    assert _n(knapsack(26, [[12, 24], [7, 13], [11, 23], [8, 15], [9, 16]])) == 51
    assert _n(knapsack(50, [[31, 70], [10, 20], [20, 39], [19, 37], [4, 7], [3, 5], [6, 10]])) == 107
    assert _n(knapsack(190, [[56, 50], [59, 50], [80, 64], [64, 46], [75, 50], [17, 5]])) == 150
