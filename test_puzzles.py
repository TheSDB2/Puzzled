# random puzzle generator and test suite
'''
===================================================================================================================
                                    CSP HARDWARE BENCHMARK & COMPARISON PROFILE                                    
===================================================================================================================
Target processor: Intel64 Family 6 Model 142 Stepping 11, GenuineIntel
Target RAM      : 15GB
Target OS       : Windows 11
Python version  : 3.14.3
-------------------------------------------------------------------------------------------------------------------

Running 10 randomized trials per difficulty tier... 

Category           | ALGORITHM          | AVG EMPTY BOXES | AVG TIME (ms)  | AVG BACKTRACKS  | PASS RATE
-------------------------------------------------------------------------------------------------------------------
Static Easy        | Baseline (DFS/BF)  | 51             | 68.4995          | 4157            | 10/10
Static Easy        | Optimized (MRV)    |  51            | 8.0993           | 0               | 10/10
-------------------------------------------------------------------------------------------------------------------

[SUCCESS] visual chart saved as 'benchmark_comparison.png
Random Easy        | Baseline (DFS/BF)  | 35             | 0.533            | 21.6            | 10/10
Random Easy        | Optimized (MRV)    |  35            | 2.3269           | 0               | 10/10
-------------------------------------------------------------------------------------------------------------------

[SUCCESS] visual chart saved as 'benchmark_comparison.png
Random Medium      | Baseline (DFS/BF)  | 45.3           | 7.2246           | 656.8           | 10/10
Random Medium      | Optimized (MRV)    |  45.3          | 4.6381           | 2.8             | 10/10
-------------------------------------------------------------------------------------------------------------------

[SUCCESS] visual chart saved as 'benchmark_comparison.png
Random Hard        | Baseline (DFS/BF)  | 56.7           | 76.6296          | 5989.6          | 10/10
Random Hard        | Optimized (MRV)    |  56.7          | 8.543            | 20.9            | 10/10
-------------------------------------------------------------------------------------------------------------------

[SUCCESS] visual chart saved as 'benchmark_comparison.png
Random Very Hard   | Baseline (DFS/BF)  | 57.6           | 106.1962         | 10037           | 10/10
Random Very Hard   | Optimized (MRV)    |  57.6          | 12.6422          | 53.9            | 10/10
-------------------------------------------------------------------------------------------------------------------
'''


import random

'''
Valiation Checker
validates a completed 9x9 sudoku board against standard CSP rules
such as 
- each row has no duplicate numbers
- each column has no duplicate numbers
- each subgrid has no duplicate numbers
boolean value true if valid, false otherwise

'''

def validate_board(board):

    # verifies board exists and is 9x9
    if not board or len(board) != 9 or len(board[0]) != 9:
        return False

    # checks rows and columns
    for i in range(9):
        row = [board[i][j] for j in range(9)]
        col = [board[j][i] for j in range(9)]

        # Valid solved board must have 9 unique non-zero values
        if set(row) != set(range(1, 10)) or set(col) != set(range(1, 10)):
            return False

        # checking subgrids
        for box_row in range(0, 9, 3):
            for box_col in range(0, 9, 3):
                subgrid_values = []
                for r in range(box_row, box_row + 3):
                    for c in range(box_col, box_col + 3):
                        subgrid_values.append(board[r][c])
                if set(subgrid_values) != set(range(1, 10)):
                    return False

    return True
    


def generate_solved_board():
    """
    Generates a fully valid, randomized solved 9x9 board
    """
    board = [[0] * 9 for _ in range(9)]

    def is_valid_cell(b, num, pos):
        row, col = pos
        for j in range(9):
            if b[row][j] == num and j != col:
                return False

        for i in range(9):
            if b[i][col] == num and i != row:
                return False


        subgrid_row = (row // 3) * 3
        subgrid_col = (col // 3) * 3
        for i in range(subgrid_row, subgrid_row + 3):
            for j in range(subgrid_col, subgrid_col + 3):
                if b[i][j] == num and (i, j) != pos:
                    return False

        return True


    def fill_board(b):
        for i in range(9):
            for j in range(9):
                if b[i][j] == 0:
                    numbers = list(range(1, 10))
                    random.shuffle(numbers) 
                    for num in numbers:
                        if is_valid_cell(b, num, (i, j)):
                            b[i][j] = num
                            if fill_board(b):
                                return True
                            b[i][j] = 0
                    return False
        return True

    fill_board(board)
    return board    

def generate_puzzle(difficulty="Medium"):
    """
    Generates a randomized puzzle of a given difficulty level
    Difficulty levels: Easy, Medium, Hard
    """

    board = generate_solved_board()

    # number of cells removed based on difficulty
    if difficulty == "Easy":
        # leaves 43-49 clues
        removals = random.randint(32, 38)
    elif difficulty == "Medium":
        # leaves 33-39 clues
        removals = random.randint(42, 48)
    elif difficulty == "Hard":
        # leaves 23-29 clues
        removals = random.randint(52, 58)

## included new difficulty level
    elif difficulty == "Very Hard":
        # leaves 21-26 clues
        removals = random.randint(55, 60)
    else:
        removals = 40

    # randomly selects and clears cells
    cells = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(cells)

    removed = 0
    for r, c in cells:
        if removed >= removals:
            break
        board[r][c] = 0
        removed += 1

    return board

# reference board from Indriupono et al. / standard baseline
TEST_SUITES = {
    "Static Easy Puzzle": [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ],

    "Random Easy Puzzle": generate_puzzle("Easy"),

    "Random Medium Puzzle": generate_puzzle("Medium"),

    "Random Hard Puzzle": generate_puzzle("Hard"),

    "Random Very Hard Puzzle": generate_puzzle("Very Hard")
}