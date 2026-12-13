"""Fixed synthetic controls for the proposed Jaaks comparison. No study inputs."""

from itertools import product


def _check(condition):
    if not condition:
        raise ValueError("unexpected synthetic control result")


def _positive(x, p, e, n=1):
    # Sums over n measurements. Both concentration ratio and efficacy use tenths.
    return x < 20 * n and (p >= 3 * n or e >= 2 * n)


def _vote(rows):
    _check(bool(rows))
    return 2 * sum(_positive(*row) for row in rows) >= len(rows)


def _vote_order():
    low, potency, efficacy, limit = (19, 2, 1), (19, 3, 1), (19, 2, 2), (20, 4, 3)
    _check([_positive(*r) for r in (low, potency, efficacy, limit)] == [False, True, True, False])
    # At least half the replicates at either anchor level.
    for a, b, expected in [(low, low, False), (potency, low, True), (low, efficacy, True)]:
        _check(any(_vote((low, row)) for row in (a, b)) == expected)

    grid = list(product((19, 20, 21), (2, 3, 4), (1, 2, 3)))
    # Ordered replicate sequences. Reference counts from exact rational means.
    results = {}
    for n, expected in [(2, [351, 10, 162, 206]), (3, [13096, 2427, 297, 3863])]:
        counts = [0] * 4
        for rows in product(grid, repeat=n):
            average = _positive(*(sum(column) for column in zip(*rows)), n=n)
            counts[2 * _vote(rows) + average] += 1
        _check(counts == expected)
        results[str(n)] = dict(zip(("neither", "mean_only", "vote_only", "both"), counts))
    example = [low, potency]
    _check(_vote(example) and not _positive(*(sum(c) for c in zip(*example)), n=2))
    total = sum(sum(row.values()) for row in results.values())
    changed = sum(row["vote_only"] + row["mean_only"] for row in results.values())
    return {"sequences": total, "disagreements": changed, "by_replicate_count": results,
            "example": {"ic50_over_max": 1.9, "potency_shifts": [2, 3],
                        "efficacy_shifts": [0.1, 0.1], "vote": True, "mean": False}}


def _score(original, validation):
    ref, test = dict(original), dict(validation)
    _check(bool(ref) and all(v in (0, 1) for v in (*ref.values(), *test.values())))
    if len(ref) != len(original) or len(test) != len(validation) or ref.keys() != test.keys():
        raise ValueError("ambiguous or unmatched identity")
    tp, fp, tn, fn = (sum((ref[k], test[k]) == pair for k in ref)
                      for pair in ((1, 1), (0, 1), (0, 0), (1, 0)))
    def ratio(a, b):
        return a / b if b else None
    return [tp, fp, tn, fn, ratio(tp, tp + fp), ratio(tp, tp + fn),
            ratio(2 * tp, 2 * tp + fp + fn)]


def _pair_identity():
    # Keys preserve model, ordered anchor and library identities, and dose.
    a, b, c, d, e = [(model, "A", "B", 1) for model in range(5)]
    original = [(a, 1), (b, 0), (c, 0), (d, 1), (e, 0)]
    validation = [(e, 0), (d, 0), (c, 1), (b, 1), (a, 1)]
    result = _score(original, validation)
    _check(result == [1, 2, 1, 1, 1/3, 1/2, 2/5])
    _check(_score(validation, original) == [1, 1, 1, 2, 1/2, 1/3, 2/5])
    _check(_score(original, original) == [2, 0, 3, 0, 1, 1, 1])
    _check(_score([(a, 1)], [(a, 0)]) == [0, 0, 0, 1, None, 0, 0])
    _check(_score([(a, 0)], [(a, 1)]) == [0, 1, 0, 0, 0, None, 0])
    _check(_score([(a, 0)], [(a, 0)]) == [0, 0, 1, 0, None, None, None])
    bad = [[], [((0, "B", "A", 1), 1)], [((0, "A", "B", 2), 1)],
           [(b, 1)], [(a, 1), (a, 1)], [(a, 1), (a, 0)]]
    for rows in bad:
        for left, right in ((rows, [(a, 1)]), ([(a, 1)], rows)):
            try:
                _score(left, right)
            except ValueError:
                continue
            raise ValueError("accepted ambiguous or unmatched identity")
    return {"score_checks": 6, "identity_rejections": 2 * len(bad),
            "example": dict(zip(("tp", "fp", "tn", "fn", "precision", "recall", "f1"), result))}


def run(goal):
    if goal == "vote-order":
        result = _vote_order()
    elif goal == "pair-identity":
        result = _pair_identity()
    else:
        raise ValueError("unknown synthetic goal")
    return {"goal": goal, "synthetic_only": True, **result}
