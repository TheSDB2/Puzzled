
# Improved HBPnP Sudoku Solver

import time
import platform
import statistics

from collections import deque
from test_puzzles import TEST_SUITES


# Splits the big grid into smaller 3x3 grids
Subgrid = [
    [(r // 3) * 3 + (c // 3) for c in range(9)]
    for r in range(9)
]


# Separates all 81 entries into coordinates for each square
All_Cords = []

All_Cords.extend([[(r, c) for c in range(9)] for r in range(9)])

All_Cords.extend([[(r, c) for r in range(9)] for c in range(9)])

All_Cords.extend([
    [(r, c)
     for r in range(box_row * 3, box_row * 3 + 3)
     for c in range(box_col * 3, box_col * 3 + 3)]
    for box_row in range(3)
    for box_col in range(3)
])


# Looks at the row, column, and 3x3 grid for a given cell
Cell_House = {}

for r in range(9):
    for c in range(9):

        Cell_House[(r, c)] = (
            r,
            c,
            Subgrid[r][c],
        )


# Computes every peer value of a cell
Peers = {}

for r in range(9):
    for c in range(9):

        peer_set = set()

        peer_set.update((r, j) for j in range(9) if j != c)

        peer_set.update((i, c) for i in range(9) if i != r)

        box_id = Subgrid[r][c]

        peer_set.update(
            (i, j)
            for i in range(9)
            for j in range(9)
            if Subgrid[i][j] == box_id and (i, j) != (r, c)
        )

        Peers[(r, c)] = peer_set


# Counts the empty spaces
def count_empty_boxes(board):

    return sum(row.count(0) for row in board)


# Prints the board currently being worked on
def print_board(board):

    for r in range(9):

        if r and r % 3 == 0:
            print("-" * 21)

        row_parts = []

        for c in range(9):

            if c and c % 3 == 0:
                row_parts.append("|")

            row_parts.append(str(board[r][c]))

        print(" ".join(row_parts))


# Checks if the board is legal
def is_valid_board(board):

    if len(board) != 9 or any(len(row) != 9 for row in board):
        return False

    for row in board:

        values = [v for v in row if v != 0]

        if any(
            not isinstance(v, int) or v < 1 or v > 9
            for v in values
        ):
            return False

        if len(values) != len(set(values)):
            return False

    for c in range(9):

        values = [
            board[r][c]
            for r in range(9)
            if board[r][c] != 0
        ]

        if len(values) != len(set(values)):
            return False

    for unit in All_Cords[18:]:

        values = [
            board[r][c]
            for r, c in unit
            if board[r][c] != 0
        ]

        if len(values) != len(set(values)):
            return False

    return True


# Begin the HBPnP process of looking for different data structures
class SudokuState:

    def __init__(self, board):

        if not is_valid_board(board):
            raise ValueError("The supplied Sudoku board is invalid.")

        self.board = [row[:] for row in board]

        self.filled_count = 81 - count_empty_boxes(self.board)

        # Creates a candidate list for each cell
        self.candidates = [
            [set() for _ in range(9)]
            for _ in range(9)
        ]

        # Counts how many times a number can show up in each house
        self.CountForHiddenSingles = [
            [[0] * 10 for _ in range(9)]
            for _ in range(3)
        ]

        for r in range(9):
            for c in range(9):

                if self.board[r][c] == 0:

                    used = set(self.board[r])

                    used.update(
                        self.board[i][c]
                        for i in range(9)
                    )

                    box_id = Subgrid[r][c]

                    used.update(
                        self.board[i][j]
                        for i in range(9)
                        for j in range(9)
                        if Subgrid[i][j] == box_id
                    )

                    options = set(range(1, 10)) - used

                    if not options:
                        raise ValueError(
                            f"No candidates available for cell "
                            f"({r + 1}, {c + 1})."
                        )

                    self.candidates[r][c] = options

                    for digit in options:
                        self._change_count(r, c, digit, 1)

    # Creates a faster independent copy of the current Sudoku state
    def clone(self):

        new_state = SudokuState.__new__(SudokuState)

        new_state.board = [row[:] for row in self.board]

        new_state.filled_count = self.filled_count

        new_state.candidates = [
            [candidates.copy() for candidates in row]
            for row in self.candidates
        ]

        new_state.CountForHiddenSingles = [
            [counts[:] for counts in unit]
            for unit in self.CountForHiddenSingles
        ]

        return new_state

    # Updates the count of times a digit can show up in a house
    def _change_count(self, r, c, digit, amount):

        row_unit, col_unit, box_unit = Cell_House[(r, c)]

        self.CountForHiddenSingles[0][row_unit][digit] += amount

        self.CountForHiddenSingles[1][col_unit][digit] += amount

        self.CountForHiddenSingles[2][box_unit][digit] += amount

    # Removes a digit from all house candidate lists if it is used
    def remove_candidate(self, r, c, digit):

        if (
            self.board[r][c] != 0
            or digit not in self.candidates[r][c]
        ):
            return True

        self.candidates[r][c].remove(digit)

        self._change_count(r, c, digit, -1)

        return bool(self.candidates[r][c])

    # Places a number into the selected cell
    def place_number(self, r, c, digit):

        if self.board[r][c] != 0:
            return self.board[r][c] == digit

        if digit not in self.candidates[r][c]:
            return False

        old_candidates = self.candidates[r][c]

        self.candidates[r][c] = set()

        for candidate in old_candidates:
            self._change_count(r, c, candidate, -1)

        self.board[r][c] = digit

        self.filled_count += 1

        for pr, pc in Peers[(r, c)]:

            if self.board[pr][pc] == 0:

                if not self.remove_candidate(pr, pc, digit):
                    return False

        return True

    # Looks at the digits already placed in a cell's house
    def unit_used_digits(self, unit_type, unit_index):

        unit = All_Cords[unit_type * 9 + unit_index]

        return {
            self.board[r][c]
            for r, c in unit
            if self.board[r][c] != 0
        }

    # Checks whether the current board contains a contradiction
    def is_contradictory(self):

        for r in range(9):
            for c in range(9):

                if (
                    self.board[r][c] == 0
                    and not self.candidates[r][c]
                ):
                    return True

        for unit_type in range(3):

            for unit_index in range(9):

                used = self.unit_used_digits(
                    unit_type,
                    unit_index
                )

                for digit in range(1, 10):

                    if digit not in used:

                        if (
                            self.CountForHiddenSingles
                            [unit_type][unit_index][digit] == 0
                        ):
                            return True

        return False


# Functions to find data structures in the proposed puzzle


# Finds hidden singles
def find_hidden_single(state):

    for unit_type in range(3):

        for unit_index in range(9):

            used = state.unit_used_digits(
                unit_type,
                unit_index
            )

            unit = All_Cords[unit_type * 9 + unit_index]

            for digit in range(1, 10):

                if digit in used:
                    continue

                if (
                    state.CountForHiddenSingles
                    [unit_type][unit_index][digit] == 1
                ):

                    for r, c in unit:

                        if (
                            state.board[r][c] == 0
                            and digit in state.candidates[r][c]
                        ):
                            return r, c, digit

    return None


# Finds lone pairs
def apply_lone_pair(state):

    for unit in All_Cords:

        pair_cells = {}

        for r, c in unit:

            if (
                state.board[r][c] == 0
                and len(state.candidates[r][c]) == 2
            ):

                key = frozenset(state.candidates[r][c])

                pair_cells.setdefault(key, []).append((r, c))

        for pair, cells in pair_cells.items():

            if len(cells) != 2:
                continue

            pair_digits = set(pair)

            pair_positions = set(cells)

            for r, c in unit:

                if (
                    state.board[r][c] == 0
                    and (r, c) not in pair_positions
                ):

                    for digit in pair_digits:

                        if digit in state.candidates[r][c]:

                            if not state.remove_candidate(
                                r, c, digit
                            ):
                                return True

                            return True

    return False


# Applies the improved HBPnP process
def pencil_and_paper(state, stats):

    while True:

        stats["pnp_passes"] += 1

        # ---------------------------------
        # STEP 1: Apply Arc Consistency
        # ---------------------------------

        before_ac = state.filled_count

        stats["ac_calls"] += 1

        if not arc_consistency(state):
            return False

        stats["ac_cells_filled"] += (
            state.filled_count - before_ac
        )

        if state.is_contradictory():
            return False

        if state.filled_count == 81:
            return True

        # ---------------------------------
        # STEP 2: Process Hidden Singles
        # ---------------------------------

        hidden_found = False

        while True:

            hidden = find_hidden_single(state)

            if hidden is None:
                break

            before_pnp = state.filled_count

            if not state.place_number(*hidden):
                return False

            stats["pnp_cells_filled"] += (
                state.filled_count - before_pnp
            )

            hidden_found = True

            if state.filled_count == 81:
                return True

        if state.is_contradictory():
            return False

        # If hidden singles were found, run AC again
        if hidden_found:
            continue

        # ---------------------------------
        # STEP 3: Look for Lone Pairs
        # ---------------------------------

        if apply_lone_pair(state):
            continue

        # ---------------------------------
        # No more deductions are possible
        # ---------------------------------

        return True


# Applies backtracking as a fallback when PnP cannot solve the puzzle
def backtracking_search(board):

    stats = {
        "ac_cells_filled": 0,
        "pnp_cells_filled": 0,
        "cells_filled": 0,
        "ac_calls": 0,
        "pnp_passes": 0,
        "recursive_steps": 0,
        "guess_count": 0,
        "guess_attempts": 0,
        "backtrack_count": 0,
        "success": False,
        "time_required_ms": 0.0,
    }

    start_time = time.perf_counter()

    try:

        initial_state = SudokuState(board)

        initial_filled = initial_state.filled_count

    except ValueError:

        stats["time_required_ms"] = round(
            (time.perf_counter() - start_time) * 1000,
            4
        )

        return stats

    # Main recursive solving function
    def solve(state):

        stats["recursive_steps"] += 1

        # First attempt AC and PnP deductions
        if not pencil_and_paper(state, stats):
            return None

        # Check whether the puzzle is solved
        if state.filled_count == 81:
            return state

        # Find the empty cell with the fewest candidates (MRV)
        best_cell = None
        best_options = None

        for r in range(9):

            for c in range(9):

                if state.board[r][c] == 0:

                    options = state.candidates[r][c]

                    if (
                        best_options is None
                        or len(options) < len(best_options)
                    ):

                        best_cell = (r, c)
                        best_options = options

                    if len(best_options) == 2:
                        break

            if (
                best_options is not None
                and len(best_options) == 2
            ):
                break

        if best_cell is None or not best_options:
            return None

        r, c = best_cell

        # A guess is needed for this cell
        stats["guess_count"] += 1

        for digit in sorted(best_options):

            stats["guess_attempts"] += 1

            # Create a faster independent state copy
            branch = state.clone()

            if branch.place_number(r, c, digit):

                result = solve(branch)

                if result is not None:
                    return result

            # This guess did not produce a solution
            stats["backtrack_count"] += 1

        return None

    # Run the solver
    solved_state = solve(initial_state)

    end_time = time.perf_counter()

    stats["time_required_ms"] = round(
        (end_time - start_time) * 1000,
        4
    )

    stats["success"] = solved_state is not None

    if solved_state is not None:

        stats["cells_filled"] = 81 - initial_filled

        # Copy the completed solution to the original board
        for r in range(9):
            board[r][:] = solved_state.board[r]

    return stats


# Prints hardware specifications for benchmarking purposes
def print_hardware_profile():

    print("=" * 100)

    print(
        f"{'Improved HBPnP Sudoku Benchmark Profile': ^100}"
    )

    print("=" * 100)

    print(
        f"Processor     : "
        f"{platform.processor() or 'Not reported by Python'}"
    )

    print(f"Logical CPUs  : {platform.os.cpu_count() if hasattr(platform, 'os') else 'Not reported'}")

    print(
        f"Platform      : "
        f"{platform.system()} {platform.release()}"
    )

    print(f"Python        : {platform.python_version()}")

    print("-" * 100)


# Applies Arc Consistency to the Sudoku state
def arc_consistency(state):

    queue = deque()
    queued = set()

    # Only cells with one candidate need to be initially processed
    for r in range(9):
        for c in range(9):

            if state.board[r][c] == 0:

                if not state.candidates[r][c]:
                    return False

                if len(state.candidates[r][c]) == 1:

                    cell = (r, c)

                    queue.append(cell)

                    queued.add(cell)

    while queue:

        r, c = queue.popleft()

        queued.discard((r, c))

        if state.board[r][c] != 0:
            continue

        options = state.candidates[r][c]

        if not options:
            return False

        # Only singleton domains can revise peers
        if len(options) != 1:
            continue

        digit = next(iter(options))

        # Place the value and remove it from peers
        if not state.place_number(r, c, digit):
            return False

        # Reconsider peers whose candidates may have become singletons
        for pr, pc in Peers[(r, c)]:

            if state.board[pr][pc] != 0:
                continue

            peer_options = state.candidates[pr][pc]

            if not peer_options:
                return False

            if len(peer_options) == 1:

                peer = (pr, pc)

                if peer not in queued:

                    queue.append(peer)

                    queued.add(peer)

    return True


# Benchmark Runner
if __name__ == "__main__":

    print_hardware_profile()

    REPETITIONS = 100
    WARMUP_RUNS = 3

    print(f"Repetitions per puzzle: {REPETITIONS}")
    print(f"Warm-up runs per puzzle: {WARMUP_RUNS}")

    print("=" * 125)

    # Stores the results for the final comparison table
    benchmark_results = []

    for name, board_data in TEST_SUITES.items():

        times = []

        backtracks = []
        recursive_steps = []
        ac_calls = []
        guess_attempts = []

        success = True

        empty_count = count_empty_boxes(board_data)

        # Warm-up runs are not included in measurements
        for _ in range(WARMUP_RUNS):

            warmup_board = [row[:] for row in board_data]

            backtracking_search(warmup_board)

        # Actual benchmark runs
        for _ in range(REPETITIONS):

            board_copy = [row[:] for row in board_data]

            metrics = backtracking_search(board_copy)

            times.append(metrics["time_required_ms"])

            backtracks.append(metrics["backtrack_count"])

            recursive_steps.append(metrics["recursive_steps"])

            ac_calls.append(metrics["ac_calls"])

            guess_attempts.append(metrics["guess_attempts"])

            if not metrics["success"]:
                success = False

        # Calculate average and median performance
        average_time = statistics.mean(times)

        median_time = statistics.median(times)

        average_backtracks = statistics.mean(backtracks)

        average_steps = statistics.mean(recursive_steps)

        average_ac = statistics.mean(ac_calls)

        average_guesses = statistics.mean(guess_attempts)

        benchmark_results.append({
            "name": name,
            "empty": empty_count,
            "average": average_time,
            "median": median_time,
            "backtracks": average_backtracks,
            "steps": average_steps,
            "ac_calls": average_ac,
            "guesses": average_guesses,
            "success": success
        })

    # ---------------------------------
    # Final Benchmark Comparison Table
    # ---------------------------------

    print("\n")
    print("=" * 125)

    print(
        f"{'HBPnP SUDOKU SOLVER PERFORMANCE RESULTS': ^125}"
    )

    print("=" * 125)

    print(
        f"{'TEST NAME':<26}"
        f"{'EMPTY':>8}"
        f"{'AVG (ms)':>13}"
        f"{'MEDIAN (ms)':>14}"
        f"{'BACKTRACKS':>14}"
        f"{'REC. STEPS':>14}"
        f"{'AC CALLS':>12}"
        f"{'GUESSES':>11}"
        f"{'STATUS':>13}"
    )

    print("-" * 125)

    for result in benchmark_results:

        status = "Solved" if result["success"] else "Failed"

        print(
            f"{result['name']:<26}"
            f"{result['empty']:>8}"
            f"{result['average']:>13.5f}"
            f"{result['median']:>14.5f}"
            f"{result['backtracks']:>14.2f}"
            f"{result['steps']:>14.2f}"
            f"{result['ac_calls']:>12.2f}"
            f"{result['guesses']:>11.2f}"
            f"{status:>13}"
        )

    print("=" * 125)

    # Overall benchmark summary
    if benchmark_results:

        all_averages = [
            result["average"]
            for result in benchmark_results
        ]

        print(
            f"\nAverage solving time across all puzzles: "
            f"{statistics.mean(all_averages):.5f} ms"
        )

        print(
            f"Total puzzles tested: {len(benchmark_results)}"
        )

        print(
            f"Successful puzzles: "
            f"{sum(result['success'] for result in benchmark_results)}"
        )

    print("=" * 125)
