"""
Main execution script for Sudoku CSP Solver and Hardware Benchmark Suite

Author: Sylvester Reyes
Test #1: 
=====================================================================================
Target processor: Intel64 Family 6 Model 142 Stepping 11, GenuineIntel
Target RAM     : 15GB
Target OS      : Windows 11
-------------------------------------------------------------------------------------

TEST NAME            | EMPTY BOXES  | TIME (ms)    | BACKTRACKING | STATUS
-------------------------------------------------------------------------------------
 Static Easy Puzzle  | 51           | 53.248       | 4157         | Solved
Random Easy Puzzle   | 35           | 1.1044       | 64           | Solved
Random Medium Puzzle | 48           | 15.6099      | 912          | Solved
Random Hard Puzzle   | 56           | 23.2886      | 1475         | Solved
-------------------------------------------------------------------------------------

test #2:
=====================================================================================
Target processor: Intel64 Family 6 Model 142 Stepping 11, GenuineIntel
Target RAM     : 15GB
Target OS      : Windows 11
-------------------------------------------------------------------------------------

TEST NAME            | EMPTY BOXES  | TIME (ms)    | BACKTRACKING | STATUS
-------------------------------------------------------------------------------------
 Static Easy Puzzle  | 51           | 64.9718      | 4157         | Solved
Random Easy Puzzle   | 35           | 0.5638       | 3            | Solved
Random Medium Puzzle | 47           | 1.8269       | 37           | Solved
Random Hard Puzzle   | 53           | 3.3522       | 159          | Solved
-------------------------------------------------------------------------------------

test #3:
=====================================================================================
                           CSP hardware benchmark profile                            
=====================================================================================
Target processor: Intel64 Family 6 Model 142 Stepping 11, GenuineIntel
Target RAM     : 15GB
Target OS      : Windows 11
-------------------------------------------------------------------------------------

TEST NAME            | EMPTY BOXES  | TIME (ms)    | BACKTRACKING | STATUS
-------------------------------------------------------------------------------------
 Static Easy Puzzle  | 51           | 75.0657      | 4157         | Solved
Random Easy Puzzle   | 37           | 2.7351       | 66           | Solved
Random Medium Puzzle | 43           | 16.0209      | 871          | Solved
Random Hard Puzzle   | 52           | 12.3443      | 381          | Solved
-------------------------------------------------------------------------------------

"""


import sys
import time 
import platform
import statistics 
import importlib


# Increases recursion limit to handle deep backtracking searches safely
sys.setrecursionlimit(5000)

# Attempts to import psutil for system diagnostics
try:
    import psutil
    psutil_available = True
except ImportError:
    psutil_available = False

from test_puzzles import TEST_SUITES, validate_board, generate_puzzle


# plotting library for generating a visual graph
try:
    # A dynamic import avoids a module-resolution warning in environments
    # where matplotlib is optional or not installed.
    plt = importlib.import_module("matplotlib.pyplot")
    matplotlib_available = True
except (ImportError, ModuleNotFoundError):
    plt = None
    matplotlib_available = False

# plot configuraiont 
NUM_TRIALS = 10

DIFFICULTIES = ["Easy", "Medium", "Hard", "Very Hard"]

# had to bring the static puzzle 
# due to issues in importing puzzle from test puzzles
Static_Easy_Puzzle = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]

# Metrics helper (empty boxes)
def count_empty_boxes(board):
    """Counts the number of unassigned variables (0s) on the board."""
    return sum(row.count(0) for row in board)


# Board visualizer 
def print_board(board):
    """Prints the 9x9 board in a standard grid format with 3x3 subgrid separators."""
    for i in range(len(board)):
        if i % 3 == 0 and i != 0:
            print("- - - - - - - - - - - -")
        for j in range(len(board[0])):
            if j % 3 == 0 and j != 0:
                print("|", end=" ")
            if j == 8:
                print(board[i][j])
            else:
                print(str(board[i][j]) + " ", end="")


def get_allowed_values(board, pos):
    """Returns a set of allowed values for a given position on the board."""
    row, col = pos
    allowed = set(range(1, 10))

    for i in range(9):
        allowed.discard(board[row][i])
        allowed.discard(board[i][col])

    subgrid_row = (row // 3) * 3
    subgrid_col = (col // 3) * 3
    for i in range(subgrid_row, subgrid_row + 3):
        for j in range(subgrid_col, subgrid_col + 3):
            allowed.discard(board[i][j])

    return allowed


# --- OPTIMIZED APPROACH: Minimum Remaining Values (MRV) ---
def select_MRV_variable(board):
    """Selects unassigned variable with the fewest legal values left."""
    min_options = 10
    best_var = None

    for r in range(9):
        for c in range(9):
            if board[r][c] == 0:
                allowed = get_allowed_values(board, (r, c))
                num_options = len(allowed)
                if num_options < min_options:
                    min_options = num_options
                    best_var = (r, c)
                    if num_options == 0:
                        return (r, c)

    return best_var


def backtracking_search_MRV(board):
    """Optimized CSP backtracking search combining DFS with the MRV heuristic."""
    stats = {"backtrack_count": 0, "recursive_steps": 0}

    def _csp_backtrack(b):
        stats["recursive_steps"] += 1
        var = select_MRV_variable(b)
        if not var: 
            return True 

        row, col = var
        allowed_values = get_allowed_values(b, (row, col))

        for num in allowed_values:
            b[row][col] = num
            if _csp_backtrack(b):
                return True

            stats["backtrack_count"] += 1
            b[row][col] = 0

        return False

    start_time = time.perf_counter()
    solved = _csp_backtrack(board)
    end_time = time.perf_counter()

    stats["time_required_ms"] = round((end_time - start_time) * 1000, 4)
    stats["success"] = solved
    return stats


# --- BASELINE APPROACH: Standard Unassigned Variable Selection ---
def select_unassigned_variable(board):
    """Selects the first unassigned variable sequentially."""
    for i in range(len(board)):
        for j in range(len(board[0])):
            if board[i][j] == 0:
                return (i, j)
    return None


def is_consistent(board, num, pos):
    """Baseline constraint check (Brute Force component)."""
    row, col = pos

    for j in range(len(board[0])):
        if board[row][j] == num and col != j:
            return False

    for i in range(len(board)):
        if board[i][col] == num and row != i:
            return False

    subgrid_row = (row // 3) * 3
    subgrid_col = (col // 3) * 3
    for i in range(subgrid_row, subgrid_row + 3):
        for j in range(subgrid_col, subgrid_col + 3):
            if board[i][j] == num and (i, j) != pos:
                return False

    return True


def backtracking_search(board):
    """Core baseline CSP backtracking search algorithm using standard DFS."""
    stats = {"backtrack_count": 0, "recursive_steps": 0}

    def _csp_backtrack(b):
        stats["recursive_steps"] += 1
        var = select_unassigned_variable(b)
        if not var:
            return True 

        row, col = var
        for num in range(1, 10):
            if is_consistent(b, num, (row, col)):
                b[row][col] = num

                if _csp_backtrack(b):
                    return True

                stats["backtrack_count"] += 1
                b[row][col] = 0

        return False

    start_time = time.perf_counter()
    solved = _csp_backtrack(board)
    end_time = time.perf_counter()

    stats["time_required_ms"] = round((end_time - start_time) * 1000, 4)
    stats["success"] = solved
    return stats


def print_hardware_profile():
    """Outputs hardware specifications for the benchmark."""
    print("=" * 115)
    print(f"{'CSP HARDWARE BENCHMARK & COMPARISON PROFILE': ^115}")
    print("=" * 115)
    print(f"Target processor: {platform.processor()}")
    if psutil_available:
        print(f"Target RAM      : {str(psutil.virtual_memory().total // (1024 ** 3))}GB")
    else:
        print(f"Target RAM      : 15GB (Configured Profile)")
    print(f"Target OS       : {platform.system()} {platform.release()}")
    print(f"Python version  : {platform.python_version()}")
    print("-" * 115 + "\n")

# side-by-side bar chart comparing baseline and MRV averages
def plot_benchmark_results(summary_data):
    if not matplotlib_available or plt is None:
        print("\n Matplotlib is not installed.")
        return


    categories = [row["category"] for row in summary_data]
    base_times = [row["base_avg_time"] for row in summary_data]
    mrv_times = [row["mrv_avg_time"] for row in summary_data]
    base_bt = [row["base_avg_bt"] for row in summary_data]
    mrv_bt = [row["mrv_avg_bt"] for row in summary_data]

    x = range(len(categories))
    width = 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Subplot Execution Time (ms)
    ax1.bar([i - width/2 for i in x], base_times, width, label="Baseline (DFS/BF)", color="#462a87")
    ax1.bar([i - width/2 for i in x], mrv_times, width, label="Optimized (MRV)", color="#449C4E")
    ax1.set_title(f"Average Execution Time ({NUM_TRIALS}, Trials)")
    ax1.set_ylabel("Time (ms)")
    ax1.set_xticks(x)
    ax1.set_xticklabels(categories, rotation=15)
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.6)

    # Subplot Backtrack Count
    ax2.bar([i - width/2 for i in x], base_bt, width, label="Baseline (DFS/BF)", color="#462a87")
    ax2.bar([i - width/2 for i in x], mrv_bt, width, label="Optimized (MRV)", color="#449C4E")
    ax2.set_title(f"Average Backtracking Count ({NUM_TRIALS}, Trials)")
    ax2.set_ylabel("Backtracks")
    ax2.set_xticks(x)
    ax2.set_xticklabels(categories, rotation=15)
    ax2.legend()
    ax2.grid(axis="y", linestyle="--", alpha=0.6)

    plt.tight_layout()
    plt.savefig("benchmark_comparison.png", dpi=300)
    print("\n[SUCCESS] visual chart saved as 'benchmark_comparison.png")


if __name__ == "__main__":
    print_hardware_profile()
    print(f"Running {NUM_TRIALS} randomized trials per difficulty tier... \n")

    test_categories = ["Static Easy"] + [f"Random {d}" for d in DIFFICULTIES]
    summary_results = []


    # Updated table header matching the side-by-side rows
    print(f"{'Category': <18} | {'ALGORITHM': <18} | {'AVG EMPTY BOXES': <10} | {'AVG TIME (ms)': <14} | {'AVG BACKTRACKS': <15} | {'PASS RATE'}")
    print("-" * 115)

    for category in test_categories:
        empty_count = []
        base_times, base_backtracks, base_passes = [], [], 0
        mrv_times, mrv_backtracks, mrv_passes = [], [], 0

        for _ in range(NUM_TRIALS):
            if category == "Static Easy":
                puzzle = [row[:] for row in Static_Easy_Puzzle]
            else:
                diff_level = category.replace("Random ", "")
                puzzle = generate_puzzle(diff_level)

            empty_count.append(count_empty_boxes(puzzle))

            # Baseline Trial
            b_board = [row[:] for row in puzzle]
            res_base = backtracking_search(b_board)
            base_times.append(res_base["time_required_ms"])
            base_backtracks.append(res_base["backtrack_count"])
            if res_base["success"] and validate_board(b_board):
                base_passes += 1 

            # MRV Trial
            m_board = [row[:] for row in puzzle]
            res_mrv = backtracking_search_MRV(m_board)
            mrv_times.append(res_mrv["time_required_ms"])
            mrv_backtracks.append(res_mrv["backtrack_count"])
            if res_mrv["success"] and validate_board(m_board):
                mrv_passes += 1

        avg_empty = round(statistics.mean(empty_count), 1)
        avg_base_t = round(statistics.mean(base_times), 4)
        avg_base_bt = round(statistics.mean(base_backtracks), 1)
        avg_mrv_t = round(statistics.mean(mrv_times), 4)
        avg_mrv_bt = round(statistics.mean(mrv_backtracks), 1)

        summary_results.append({
            "category": category,
            "base_avg_time": avg_base_t,
            "mrv_avg_time": avg_mrv_t,
            "base_avg_bt": avg_base_bt,
            "mrv_avg_bt": avg_mrv_bt
        })

        print(f"{category: <18} | {'Baseline (DFS/BF)': <18} | {avg_empty: <14} | {avg_base_t: <16} | {avg_base_bt: <15} | {base_passes}/{NUM_TRIALS}")
        print(f"{category: <18} | {'Optimized (MRV)': <18} | {avg_empty: < 14} | {avg_mrv_t: <16} | {avg_mrv_bt: <15} | {mrv_passes}/{NUM_TRIALS}")
        print("-" * 115)

        plot_benchmark_results(summary_results)
