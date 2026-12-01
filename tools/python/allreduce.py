"""Ring all-reduce cost model: why one slow link drags a whole training job. Status: unit tested.
Textbook alpha-beta model (from memory): a ring of n ranks takes 2(n-1) steps; each step sends S/n bytes
over every link at once, so the step lasts as long as the slowest link. Real NCCL picks rings, trees and
NVLink paths; this is the interview-level picture, not a predictor.

  python3 -m tools.python.allreduce --gb 2 --ranks 64 --link-gbps 50 --slow-gbps 5
"""

import argparse
import statistics


def ring_time(size_bytes, links_bytes_s, latency_s=5e-6):
    n = len(links_bytes_s)
    if n < 2:
        return 0.0
    return 2 * (n - 1) * (latency_s + (size_bytes / n) / min(links_bytes_s))


def bus_bandwidth(size_bytes, n, seconds):
    """nccl-tests style busbw: algbw x 2(n-1)/n, comparable to link speed."""
    return (size_bytes / seconds) * 2 * (n - 1) / n


def step_slowdown(compute_s, grad_bytes, links, healthy_gbps, latency_s=5e-6):
    """Step time with these links divided by step time with all links healthy (no overlap)."""
    bad = compute_s + ring_time(grad_bytes, links, latency_s)
    good = compute_s + ring_time(grad_bytes, [healthy_gbps] * len(links), latency_s)
    return bad / good


def slow_links(busbw_by_link, fraction=0.8):
    med = statistics.median(busbw_by_link.values())
    return sorted(k for k, v in busbw_by_link.items() if v < fraction * med)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--gb", type=float, default=2)
    ap.add_argument("--ranks", type=int, default=64)
    ap.add_argument("--link-gbps", type=float, default=50, help="GB/s per link")
    ap.add_argument("--slow-gbps", type=float, default=5)
    ap.add_argument("--compute-s", type=float, default=0.5)
    a = ap.parse_args()
    healthy = [a.link_gbps * 1e9] * a.ranks
    one_bad = healthy[:-1] + [a.slow_gbps * 1e9]
    print(f"all-reduce healthy {ring_time(a.gb * 1e9, healthy) * 1e3:.1f} ms, "
          f"one slow link {ring_time(a.gb * 1e9, one_bad) * 1e3:.1f} ms, "
          f"step slowdown x{step_slowdown(a.compute_s, a.gb * 1e9, one_bad, a.link_gbps * 1e9):.2f}")
