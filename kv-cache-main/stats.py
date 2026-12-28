"""The sums behind a verdict. A loss is counted question by question: the same question with the cache squeezed and not squeezed."""
import math
MAIN, EXTRA = 2.638, 1.960                                       # 95% for six comparisons together, 95% for one
def paired(d, z):
    """d: list of (group, change), change is +1 won, -1 lost, 0 the same. Gives points: change, lower end, upper end.
    Range for paired answers by Bonett and Price (2012): one made-up won and one made-up lost answer are added, so it never has no width.
    If questions with the same tools go together, the range is made wider by as much as that shows in the data, never narrower."""
    n = len(d); won = sum(x > 0 for _, x in d); lost = sum(x < 0 for _, x in d); mean = (won - lost) / n
    p, q = (won + 1) / (n + 2), (lost + 1) / (n + 2); var = (p + q - (p - q) ** 2) / (n + 2)
    one = sum((x - mean) ** 2 for _, x in d) / (n * (n - 1)); g = {}
    for k, x in d: g[k] = g.get(k, 0) + x - mean
    many = len(g) / (len(g) - 1) * sum(v * v for v in g.values()) / n ** 2
    half = z * math.sqrt(var * max(1, many / one if one else 1)); return 100 * mean, 100 * (p - q - half), 100 * (p - q + half)
def mean_range(d, z):
    """The same for a gap between two models, where a change can be 2. Ordinary range by groups."""
    n = len(d); mean = sum(x for _, x in d) / n; g = {}
    for k, x in d: g[k] = g.get(k, 0) + x - mean
    half = z * math.sqrt(max(len(g) / (len(g) - 1) * sum(v * v for v in g.values()), 1) / n ** 2); return 100 * mean, 100 * (mean - half), 100 * (mean + half)
def verdict(change, low, high, noise):
    """breaks: 5 points or more lost, the whole range under zero, and more than the ordinary noise. safe to 5 points: the whole range is above minus 5."""
    if change <= -5 and high < 0 and -change > abs(noise): return "BREAKS"
    return "SAFE TO 5 POINTS" if low > -5 else "NOT CLEAR"
