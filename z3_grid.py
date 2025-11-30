from z3 import Solver, Int, sat, Distinct, Sum

s = Solver()
N = 3
t_sum = 15

grid = [[Int(f"x_{r}{c}") for c in range(N)] for r in range(N)]

flat_grid = [c for row in grid for c in row]
s.add(Distinct(flat_grid))

for x in flat_grid:
    s.add(x > 0, x < 10)

for r in range(N):
    s.add(Sum(grid[r]) == t_sum)

for c in range(N):
    col = [grid[r][c] for r in range(N)]
    s.add(Sum(col) == t_sum)

diag_1 = [grid[i][i] for i in range(N)]
s.add(Sum(diag_1) == t_sum)

diag_2 = [grid[i][N - 1 - i] for i in range(N)]
s.add(Sum(diag_2) == t_sum)

if s.check() == sat:
    m = s.model()
    for row in grid:
        print([m.evaluate(c) for c in row])
else:
    print("Unsatisfiable")
