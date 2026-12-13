"""
benchmark.py
------------
Performance measurement of generate_fibonacci() using Python's timeit.
Every number returned here is a real measurement taken on the machine that
runs the app - nothing is estimated or pre-filled.
"""

import timeit

from fibonacci import generate_fibonacci

SIZE_OPTIONS = [10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000]
DEFAULT_SIZES = [10, 50, 100, 500, 1000, 5000]


def time_generation(n, number=200, repeat=5):
    """Time ONE call of generate_fibonacci(n), in seconds.

    timeit calls the function ``number`` times per run and the run is repeated
    ``repeat`` times. The fastest run is used (it is the least disturbed by
    other programs) and divided by ``number`` to get the time of a single call.
    """
    timer = timeit.Timer(lambda: generate_fibonacci(n))
    best_total = min(timer.repeat(repeat=repeat, number=number))
    return best_total / number


def run_benchmark(sizes=None, number=200, repeat=5):
    """Benchmark several input sizes.

    Returns:
        list[dict]: one dictionary per size (sorted by n) with the keys
        n, elements, seconds, milliseconds, microseconds,
        ns_per_element and relative (time compared with the smallest n).
    """
    sizes = sorted(set(sizes or DEFAULT_SIZES))
    results = []
    for n in sizes:
        seconds = time_generation(n, number, repeat)
        results.append({
            "n": n,
            "elements": n + 1,
            "seconds": seconds,
            "milliseconds": seconds * 1_000,
            "microseconds": seconds * 1_000_000,
            "ns_per_element": seconds * 1_000_000_000 / (n + 1),
        })
    base = results[0]["seconds"]
    for row in results:
        row["relative"] = row["seconds"] / base
    return results


def format_time(seconds):
    """Human friendly time: ns, µs, ms or s."""
    if seconds < 1e-6:
        return f"{seconds * 1e9:.0f} ns"
    if seconds < 1e-3:
        return f"{seconds * 1e6:.2f} µs"
    if seconds < 1:
        return f"{seconds * 1e3:.3f} ms"
    return f"{seconds:.3f} s"


if __name__ == "__main__":
    for row in run_benchmark():
        print(f"n={row['n']:>6}  elements={row['elements']:>6}  "
              f"time={format_time(row['seconds']):>10}  x{row['relative']:.1f}")
