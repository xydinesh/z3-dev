from z3 import Solver, Int, Distinct, sat

puzzle = [
    [0, 0, 0, 2, 6, 0, 7, 0, 1],
    [6, 8, 0, 0, 7, 0, 0, 9, 0],
    [1, 9, 0, 0, 0, 4, 5, 0, 0],
    [8, 2, 0, 1, 0, 0, 0, 4, 0],
    [0, 0, 4, 6, 0, 2, 9, 0, 0],
    [0, 5, 0, 0, 0, 3, 0, 2, 8],
    [0, 0, 9, 3, 0, 0, 0, 7, 4],
    [0, 4, 0, 0, 5, 0, 0, 3, 6],
    [7, 0, 3, 0, 1, 8, 0, 0, 0],
]

puzzle_2 = [
    [0, 0, 3, 0, 2, 0, 6, 0, 0],
    [9, 0, 0, 3, 0, 5, 0, 0, 1],
    [0, 0, 1, 8, 0, 6, 4, 0, 0],
    [0, 0, 8, 1, 0, 2, 9, 0, 0],
    [7, 0, 0, 0, 0, 0, 0, 0, 8],
    [0, 0, 6, 7, 0, 8, 2, 0, 0],
    [0, 0, 2, 6, 0, 9, 5, 0, 0],
    [8, 0, 0, 2, 0, 3, 0, 0, 9],
    [0, 0, 5, 0, 1, 0, 3, 0, 0],
]


def solve_sudoku(puzzle):
    N = 9
    s = Solver()

    grid = [[Int(f"x_{r}{c}") for c in range(N)] for r in range(N)]
    flat_grid = [c for row in grid for c in row]
    for x in flat_grid:
        s.add(x > 0, x < 10)

    for row in grid:
        s.add(Distinct(row))

    for c in range(N):
        col = [grid[r][c] for r in range(N)]
        s.add(Distinct(col))

    for r in range(N):
        for c in range(N):
            if puzzle[r][c] > 0:
                s.add(grid[r][c] == puzzle[r][c])

    sub_grid = [[] for r in range(N)]
    for r in range(N):
        for c in range(N):
            sr = int(r / 3) * 3 + int(c / 3)
            sub_grid[sr].append(grid[r][c])

    for row in sub_grid:
        s.add(Distinct(row))

    if s.check() == sat:
        m = s.model()
        for row in grid:
            print([m.evaluate(c) for c in row])
    else:
        print("Unsatisfiable")
    print("======================================")


if __name__ == "__main__":
    solve_sudoku(puzzle)
    solve_sudoku(puzzle_2)
