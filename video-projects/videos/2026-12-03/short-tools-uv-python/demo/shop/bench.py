"""Pure-Python workload run on each interpreter. Prints one JSON line."""
import json, sys, time, statistics

def nbody(n=200_000):
    x, y, vx, vy = 1.0, 0.0, 0.0, 0.5
    for _ in range(n):
        r3 = (x * x + y * y) ** 1.5
        vx -= x / r3 * 0.001; vy -= y / r3 * 0.001
        x += vx * 0.001; y += vy * 0.001
    return x

def words(n=300_000):
    text = ("the quick brown fox jumps over the lazy dog " * 50).split()
    counts = {}
    for i in range(n):
        w = text[i % len(text)]
        counts[w] = counts.get(w, 0) + 1
    return len(counts)

def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)

def objs(n=200_000):
    class P:
        __slots__ = ("a", "b")
        def __init__(self, a, b): self.a, self.b = a, b
    return sum(P(i, i + 1).b for i in range(n))

def sort_strs(n=200_000):
    return sorted(str(i * 7919 % 100_003) for i in range(n))[0]

TASKS = {"nbody": nbody, "words": words, "fib": lambda: fib(25), "objects": objs, "sort": sort_strs}

def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    out = {"python": sys.version.split()[0]}
    scale = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    totals, per = [], {k: [] for k in TASKS}
    for _ in range(rounds):
        t0 = time.perf_counter()
        for k, f in TASKS.items():
            t1 = time.perf_counter()
            for _ in range(scale):
                f()
            per[k].append(time.perf_counter() - t1)
        totals.append(time.perf_counter() - t0)
    out["scale"] = scale
    out["task_median_s"] = {k: round(statistics.median(v), 3) for k, v in per.items()}
    out["median_s"] = round(statistics.median(totals), 4)
    out["rounds"] = [round(t, 4) for t in totals]
    print(json.dumps(out))

if __name__ == "__main__":
    main()
