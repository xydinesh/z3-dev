from z3 import Solver, Int, sat

x = Int("x")
y = Int("y")

s = Solver()

s.add(x > 2)
s.add(y > 10)
s.add(x + y == 25)

result = s.check()
if result == sat:
    print(s.model())
