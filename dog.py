from z3 import *

x = Int('x')
y = Int('y')

s = Solver()

s.add(x > 0)
s.add(y > 0)
s.add(2*x + 4*y == 100)
s.add(x + y == 30)

result = s.check()
if result == sat:
    print(s.model())
