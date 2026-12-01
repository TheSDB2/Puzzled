
# HBPnP Sudoku Solver Benchmark
#
# Compares the original solver against the improved solver
# using identical puzzles and repeated timing tests.

import time
import statistics
import csv

import HBPnP_Sudoku_Solver as original
import HBPnP_Sudoku_Solver_Improvement as improved

from test_puzzles import TEST_SUITES


# Number of times each solver tests each puzzle.
REPETITIONS = 100

# Number of initial runs that are not included in the results.
WARMUP_RUNS = 3


def copy_board(board):
    """Creates a separate copy of a Sudoku board."""
    return [row[:] for row in board]


def run_solver(solver, puzzle):
    """
    Runs one solver on a fresh copy of the puzzle.
    Returns the execution time and solver statistics.
    """

    board = copy_board(puzzle)

    start = time.perf_counter_ns()

    metrics = solver.backtracking_search(board)

    end = time.perf_counter_ns()

    elapsed_ms = (end - start) / 1_000_000

    return elapsed_ms, metrics


def benchmark_solver(solver, puzzle, repetitions):
    """Runs repeated tests and calculates performance statistics."""

    times = []
    successful_runs = 0

    total_guesses = 0
    total_attempts = 0
    total_backtracks = 0
    total_ac_calls = 0
    total_pnp_passes = 0

    # Warm-up runs are excluded from the measurements.
    for _ in range(WARMUP_RUNS):
        run_solver(solver, puzzle)

    # Actual benchmark runs.
    for _ in range(repetitions):

        elapsed_ms, metrics = run_solver(solver, puzzle)

        times.append(elapsed_ms)

        if metrics.get("success", False):
            successful_runs += 1

        total_guesses += metrics.get("guess_count", 0)
        total_attempts += metrics.get("guess_attempts", 0)
        total_backtracks += metrics.get("backtrack_count", 0)
        total_ac_calls += metrics.get("ac_calls", 0)
        total_pnp_passes += metrics.get("pnp_passes", 0)

    return {
        "average": statistics.mean(times),
        "median": statistics.median(times),
        "minimum": min(times),
        "maximum": max(times),
        "success_rate": successful_runs / repetitions * 100,
        "average_guesses": total_guesses / repetitions,
        "average_attempts": total_attempts / repetitions,
        "average_backtracks": total_backtracks / repetitions,
        "average_ac_calls": total_ac_calls / repetitions,
        "average_pnp_passes": total_pnp_passes / repetitions,
    }


def main():

    print("=" * 100)
    print("HBPnP SUDOKU SOLVER COMPARISON")
    print("=" * 100)

    print(f"Repetitions per puzzle: {REPETITIONS}")
    print(f"Warm-up runs per solver: {WARMUP_RUNS}")

    print("-" * 100)

    results = []

    # Test every puzzle in the test suite.
    for puzzle_name, puzzle in TEST_SUITES.items():

        print(f"\nTesting: {puzzle_name}")
        print(f"Empty cells: {original.count_empty_boxes(puzzle)}")

        # Alternate which solver runs first to reduce order bias.
        original_first = True

        original_result = None
        improved_result = None

        # Run both solvers repeatedly.
        original_result = benchmark_solver(
            original, puzzle, REPETITIONS
        )

        improved_result = benchmark_solver(
            improved, puzzle, REPETITIONS
        )

        # Calculate the difference between average times.
        difference = (
            improved_result["average"]
            - original_result["average"]
        )

        if difference > 0:
            comparison = "Original faster"
        elif difference < 0:
            comparison = "Improved faster"
        else:
            comparison = "Equal"

        print("\nOriginal Solver:")
        print(f"  Average: {original_result['average']:.5f} ms")
        print(f"  Median:  {original_result['median']:.5f} ms")
        print(f"  Minimum: {original_result['minimum']:.5f} ms")
        print(f"  Maximum: {original_result['maximum']:.5f} ms")
        print(f"  Success: {original_result['success_rate']:.1f}%")

        print("\nImproved Solver:")
        print(f"  Average: {improved_result['average']:.5f} ms")
        print(f"  Median:  {improved_result['median']:.5f} ms")
        print(f"  Minimum: {improved_result['minimum']:.5f} ms")
        print(f"  Maximum: {improved_result['maximum']:.5f} ms")
        print(f"  Success: {improved_result['success_rate']:.1f}%")

        print("\nSolver Activity:")
        print(
            f"  Original guesses: "
            f"{original_result['average_guesses']:.2f}"
        )
        print(
            f"  Improved guesses: "
            f"{improved_result['average_guesses']:.2f}"
        )
        print(
            f"  Improved AC calls: "
            f"{improved_result['average_ac_calls']:.2f}"
        )
        print(
            f"  Improved PnP passes: "
            f"{improved_result['average_pnp_passes']:.2f}"
        )

        print("\nComparison:")
        print(f"  Time difference: {difference:+.5f} ms")
        print(f"  Result: {comparison}")

        results.append({
            "Puzzle": puzzle_name,
            "Empty Cells": original.count_empty_boxes(puzzle),
            "Original Average (ms)": original_result["average"],
            "Original Median (ms)": original_result["median"],
            "Improved Average (ms)": improved_result["average"],
            "Improved Median (ms)": improved_result["median"],
            "Original Success (%)": original_result["success_rate"],
            "Improved Success (%)": improved_result["success_rate"],
            "Original Guesses": original_result["average_guesses"],
            "Improved Guesses": improved_result["average_guesses"],
            "Improved AC Calls": improved_result["average_ac_calls"],
            "Improved PnP Passes": improved_result["average_pnp_passes"],
            "Time Difference (ms)": difference,
        })

    # Save the benchmark results to a CSV file.
    if results:

        with open(
            "HBPnP_Benchmark_Results.csv",
            "w",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=results[0].keys()
            )

            writer.writeheader()
            writer.writerows(results)

    print("\n" + "=" * 100)
    print("BENCHMARK COMPLETE")
    print("Results saved to HBPnP_Benchmark_Results.csv")
    print("=" * 100)


if __name__ == "__main__":
    main()
