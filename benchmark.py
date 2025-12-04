#!/usr/bin/env python3
import argparse
import subprocess
import time
import matplotlib.pyplot as plt
import os

def time_run(filename, runs=5):
    """
    Runs Project.py <filename> several times and returns
    the average runtime in milliseconds.
    """
    total = 0.0
    for _ in range(runs):
        start = time.perf_counter()
        subprocess.run(
            ["python3", "Project.py", filename],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        end = time.perf_counter()
        total += (end - start)
    return (total / runs) * 1000.0  # convert to ms


def main():
    parser = argparse.ArgumentParser(description="Benchmark Project.py on multiple grids.")
    parser.add_argument("--tiny", required=True, help="Path to tiny.txt")
    parser.add_argument("--small", required=True, help="Path to small.txt")
    parser.add_argument("--rect", required=True, help="Path to rect.txt")
    parser.add_argument("--large", required=True, help="Path to large.txt")
    args = parser.parse_args()

    files = {
        "tiny": args.tiny,
        "small": args.small,
        "rect": args.rect,
        "large": args.large,
    }

    # Measure runtimes
    results = {}
    for name, path in files.items():
        print(f"Benchmarking {name} ({path}) ...")
        avg_ms = time_run(path, runs=5)
        results[name] = avg_ms

    print("\n=== Average Runtimes (ms) ===")
    for name, t in results.items():
        print(f"{name}: {t:.4f} ms")

    # Prepare data for graph
    labels = list(results.keys())
    values = [results[k] for k in labels]

    plt.figure(figsize=(7,5))
    plt.bar(labels, values)
    plt.yscale("log")  # log-scale so all bar heights are visible
    plt.xlabel("Input graph")
    plt.ylabel("Runtime (ms, log scale)")
    plt.title("Runtime vs Input Graph (Log Scale)")
    plt.tight_layout()

    # Save plot in same directory as benchmark.py
    out_path = os.path.join(os.getcwd(), "benchmark.png")
    plt.savefig(out_path)

    print(f"\nSaved runtime plot to: {out_path}")


if __name__ == "__main__":
    main()
